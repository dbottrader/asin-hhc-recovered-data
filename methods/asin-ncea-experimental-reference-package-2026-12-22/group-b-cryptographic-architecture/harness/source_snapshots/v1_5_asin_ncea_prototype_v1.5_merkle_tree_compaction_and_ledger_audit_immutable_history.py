# ASIN-NCEA Prototype v1.5 — Merkle Tree Compaction and Ledger Audit (IMMUTABLE HISTORY)
# Author: CP8 / HARMONYOS
# Architecture: MERKLE-PAL–PoG–NCEA–Fusion (Ledger Compaction and Proof-of-Audit)
# Purpose: Implements Merkle Tree compaction for the PoG Ledger, ensuring cryptographic commitment to the full execution history for efficient, immutable audit.

# DEPENDENCIES:
# Requires: pip install pycryptodomex cupy numpy

import hashlib
import struct
import math
import zlib
import sys
import time 
import concurrent.futures 
import json 
import os   
from Crypto.PublicKey import Ed25519
from Crypto.Signature import Ed25519 as Ed25519Signature
from Crypto.Hash import SHA256
from Crypto.Cipher import ChaCha20
from typing import Dict, Any, Optional, List

# --- HARDWARE ACCELERATION CHECK & CONFIG ---
try:
   import cupy as xp
   if xp.cuda.is_available():
       GPU_MODE = True
       CUDA_STREAM = xp.cuda.get_current_stream()
       xp.random.random() 
       PLATFORM_SYNC = "CUDA_STREAM"
       # xp.cuda.set_allocator(xp.cuda.MemoryPool().malloc) # Ensure deterministic memory behavior
       print(f"HARMONIC ACCELERATION: GPU Tensor Core (CuPy) ENABLED. PAL Lock: {PLATFORM_SYNC}.")
   else:
       import numpy as xp
       GPU_MODE = False
       PLATFORM_SYNC = "CPU_VECTOR"
       print("HARMONIC ACCELERATION: CPU Vectorization (NumPy) FALLBACK. CUDA not available.")
except ImportError:
   import numpy as xp
   GPU_MODE = False
   PLATFORM_SYNC = "CPU_VECTOR"
   print("HARMONIC ACCELERATION: CPU Vectorization (NumPy) FALLBACK. CuPy not found.")

# --- CORE ARCHITECTURAL CONSTANTS ---
HHC = {'energy': 741, 'form': 963, 'value': 528, 'core': 428} # Harmonic Frequencies (Hz)
TIME_INCREMENT = 1/10000.0 # Time step (t) for the superposition generator
THREAD_COUNT = 4           
CHUNK_SIZE = 4096          
STATE_FILE = "ASIN_NCEA_adaptive_state.json" 
KEY_FILE = "ASIN_NCEA_identity.pem" 
PUB_KEY_EXPORT = "ASIN_NCEA_identity.pub" 
PoG_LEDGER_FILE = "PoG_consensus_ledger.json" 

# Key Rotation Configuration
MAX_RUNS_BEFORE_ROTATION = 10 
FP16_MODE = GPU_MODE 
FP_TYPE = xp.float16 if FP16_MODE else xp.float64
print(f"PRECISION LOCK: {FP_TYPE} (FP16 Acceleration: {FP16_MODE})")
SYSTEM_ID_V15 = "ASIN_NC_0005_Merkle_Compaction_Audit" # NEW System ID reflecting Merkle Tree focus

# --- PLATFORM ABSTRACTION LAYER (PAL) - UNCHANGED ---

class PlatformAbstractionLayer:
   """Conceptual layer to manage hardware context and synchronization barrier."""
   def __init__(self, backend_mode: str):
       if backend_mode == "CUDA_STREAM":
           self.mode = "CUDA_STREAM"
       elif backend_mode == "CPU_VECTOR":
           self.mode = "CPU_VECTOR"
       else:
           self.mode = "WebGPU_Wasm" 

   def get_backend_id(self) -> str:
       """Returns the specific hardware/software backend identifier."""
       return self.mode
       
   def synchronize(self):
       """Forces host-device synchronization for deterministic latency."""
       if self.mode == "CUDA_STREAM":
           try:
               CUDA_STREAM.synchronize()
           except Exception as e:
               print(f"PAL Sync FAILURE: CUDA Stream error: {e}")
       elif self.mode == "WebGPU_Wasm":
           time.sleep(0.00001) 
       pass 

PAL = PlatformAbstractionLayer(PLATFORM_SYNC)

# --- IDENTITY ANCHOR (ED25519 KEY MANAGEMENT) - UNCHANGED ---

def _export_public_key(key: Ed25519.Ed25519Key):
   """Exports the public key for multi-node synchronization."""
   pub_key_pem = key.public_key().export_key(format='PEM')
   with open(PUB_KEY_EXPORT, 'wb') as f:
       f.write(pub_key_pem)

def _load_or_generate_identity_keys(runs_count: int = 0) -> Ed25519.Ed25519Key:
   """Loads, rotates, or generates the persistent Ed25519 key pair."""
   # [Identical key logic from v1.4]
   should_rotate = os.path.exists(KEY_FILE) and (runs_count >= MAX_RUNS_BEFORE_ROTATION)
   
   if os.path.exists(KEY_FILE) and not should_rotate:
       try:
           with open(KEY_FILE, 'rt') as f:
               key = Ed25519.import_key(f.read())
           pub_hash = hashlib.sha256(key.public_key().export_key()).hexdigest()[:8]
           print(f"Loaded Identity Anchor (Run {runs_count+1}/{MAX_RUNS_BEFORE_ROTATION}): Hash: {pub_hash}...")
           _export_public_key(key)
           return key
       except Exception:
           print("FATAL KEY ERROR: Could not load Identity Key. Regenerating.")

   key = Ed25519.generate()
   with open(KEY_FILE, 'wt') as f:
       f.write(key.export_key(format='PEM'))
   
   pub_hash = hashlib.sha256(key.public_key().export_key()).hexdigest()[:8]
   if should_rotate:
       print(f"Key Rotation Protocol Engaged. Generated NEW Identity Anchor: Hash: {pub_hash}...")
   else:
       print(f"Generated Initial Identity Anchor: Hash: {pub_hash}...")
       
   _export_public_key(key)
   return key

# --- MERKLE TREE COMPACTION PRIMITIVES ---

def _hash_ledger_entry(entry: Dict[str, Any]) -> bytes:
   """
   Creates a deterministic SHA256 hash of a single ledger entry (leaf node).
   Excludes the 'merkle_root' field to ensure the leaf hash is stable across audit.
   """
   temp_entry = entry.copy()
   temp_entry.pop('merkle_root', None) # Exclude the root for consistent leaf hashing
   
   # Deterministic JSON serialization is mandatory for consistent hashing
   entry_string = json.dumps(temp_entry, sort_keys=True)
   return SHA256.new(entry_string.encode('utf-8')).digest()

def _build_merkle_tree(hashes: List[bytes]) -> str:
   """
   Computes the Merkle Root from a list of leaf hashes (SHA256).
   Handles odd numbers by duplicating the last hash.
   """
   if not hashes:
       return '0' * 64 # Genesis Merkle Root
   
   current_level = hashes[:]
   
   while len(current_level) > 1:
       next_level = []
       # Handle odd number of nodes by duplicating the last one
       if len(current_level) % 2 != 0:
           current_level.append(current_level[-1]) 
           
       for i in range(0, len(current_level), 2):
           left = current_level[i]
           right = current_level[i+1]
           
           # Concatenate and hash the pair. Sort ensures canonical ordering (left+right)
           combined = hashlib.sha256(left + right).digest() 
           next_level.append(combined)
           
       current_level = next_level
       
   return current_level[0].hex()

def calculate_merkle_root(ledger: List[Dict[str, Any]]) -> str:
   """Calculates the Merkle Root for the entire current PoG ledger."""
   leaf_hashes = [_hash_ledger_entry(entry) for entry in ledger]
   return _build_merkle_tree(leaf_hashes)

def audit_pog_ledger(ledger: List[Dict[str, Any]]) -> bool:
   """
   Verifies the entire PoG ledger by recalculating the Merkle Root and comparing
   it to the committed root in the final entry.
   """
   if not ledger:
       return True # Empty ledger is trivially true
       
   committed_root = ledger[-1].get('merkle_root')
   if not committed_root:
       print("AUDIT FAIL: Final entry is missing Merkle Root commitment.")
       return False
       
   # Recalculate the root of all entries (up to and including the last one)
   recalculated_root = calculate_merkle_root(ledger)
   
   if recalculated_root == committed_root:
       print(f"AUDIT SUCCESS: Merkle Root {committed_root[:8]}... Verified. Ledger is immutable.")
       return True
   else:
       print(f"AUDIT FAIL: Merkle Root Mismatch.")
       print(f"  Committed Root: {committed_root[:16]}...")
       print(f"  Recalculated Root: {recalculated_root[:16]}...")
       return False

# --- PROOF-OF-GENESIS (PoG) LEDGER PRIMITIVE ---
def _load_pog_ledger() -> list:
   """Loads the synchronization ledger history."""
   if os.path.exists(PoG_LEDGER_FILE):
       with open(PoG_LEDGER_FILE, 'r') as f:
           try:
               return json.load(f)
           except json.JSONDecodeError:
               return []
   return []

def _save_pog_ledger(ledger_entry: Dict[str, Any]):
   """Saves a new attestation entry to the synchronization ledger, including Merkle Root."""
   ledger = _load_pog_ledger()
   
   # 1. Temporarily append the new entry to calculate the Merkle Root of the complete set
   ledger.append(ledger_entry) 
   
   # 2. Calculate the Merkle Root of the entire chain (up to and including this entry)
   merkle_root = calculate_merkle_root(ledger)
   
   # 3. Commit the root to the new ledger entry
   ledger_entry['merkle_root'] = merkle_root
   
   # 4. Write the full, updated ledger back to disk
   with open(PoG_LEDGER_FILE, 'w') as f:
       json.dump(ledger, f, indent=4)
       
   print(f"PoG LEDGER: Saved Run {ledger_entry['run_count']}. Merkle Root Committed: {merkle_root[:8]}...")
   
# --- FEDERATED GOSSIP CONSENSUS PRIMITIVE - UNCHANGED ---

def _simulate_gossip_consensus(attestation_entry: Dict[str, Any], pub_key: Ed25519.Ed25519Key) -> bool:
   """Mocks a peer-node receiving an attestation and verifying its integrity and chain linkage."""
   att_sig_hex = attestation_entry.get('attestation_sig')
   att_integrity_hash_hex = attestation_entry.get('integrity_hash')
   att_prev_sig_hash = attestation_entry.get('prev_sig_hash')
   att_backend = attestation_entry.get('pal_backend')
   
   if not all([att_sig_hex, att_integrity_hash_hex]):
       print("GOSSIP FAIL: Missing critical fields.")
       return False
   
   try:
       verifier = Ed25519Signature.new(pub_key)
       verifier.verify(SHA256.new(bytes.fromhex(att_integrity_hash_hex)), bytes.fromhex(att_sig_hex))
       
       # print(f"GOSSIP SUCCESS (Peer Verified): Run {attestation_entry['run_count']} on backend '{att_backend}'.")
       # print(f"  Chain Link (Prev Sig Hash): {att_prev_sig_hash[:8]}...")
       return True
       
   except ValueError:
       print(f"GOSSIP FAIL (Cryptography): Signature mismatch on Run {attestation_entry['run_count']}.")
       return False
   except Exception as e:
       print(f"GOSSIP FAIL (Verification Error): {e}")
       return False


# --- ENTROPY CONTINUITY (PERSISTENCE LAYER) - UNCHANGED ---

def _calculate_state_hash(state_data: dict) -> bytes:
   """Calculates SHA256 hash of the state data (excluding non-data fields)."""
   temp_state = state_data.copy()
   temp_state.pop('integrity_hash', None)
   temp_state.pop('identity_signature', None) 
   temp_state.pop('prev_signature_hash', None) 
   temp_state.pop('runs_since_last_rotation', None) 
   temp_state.pop('harmonic_phase_stamp', None) 
   
   state_string = json.dumps(temp_state, sort_keys=True)
   return SHA256.new(state_string.encode()).digest()

def load_adaptive_state(system_key) -> dict:
   """Loads and validates the adaptive state, including the signature chain."""
   
   DEFAULT_STATE = {
       'last_jitter_us': 0.0, 
       'runs_since_last_rotation': 0, 
       'prev_signature_hash': '0' * 64,
       'harmonic_phase_stamp': 0.0 
   }

   if not os.path.exists(STATE_FILE):
       return DEFAULT_STATE

   # [Identical state validation logic from v1.4]
   try:
       with open(STATE_FILE, 'r') as f:
           state = json.load(f)

       stored_hash = state.get('integrity_hash')
       current_hash_bytes = _calculate_state_hash(state)
       current_hash_hex = current_hash_bytes.hex()

       if not stored_hash or stored_hash != current_hash_hex:
           print("FATAL HARMONIC ANOMALY: Integrity hash mismatch. Resetting phase correction.")
           return DEFAULT_STATE
       
       stored_signature_hex = state.get('identity_signature')
       if not stored_signature_hex:
           return DEFAULT_STATE

       verifier = Ed25519Signature.new(system_key.public_key())
       try:
           verifier.verify(SHA256.new(current_hash_bytes), bytes.fromhex(stored_signature_hex))
       except ValueError:
           print("FATAL HARMONIC ANOMALY: Identity signature mismatch. Resetting.")
           return DEFAULT_STATE

       prev_sig_hash = state.get('prev_signature_hash', '0' * 64)
       runs_count = state.get('runs_since_last_rotation', 0)
       
       log_status = f"Last Jitter = {state.get('last_jitter_us', 0.0):.3f} µs. Run: {runs_count+1}. Chain Integrity: TRUE (Prev Hash: {prev_sig_hash[:8]}...)."
       print(f"Loaded Adaptive State: {log_status}")
       
       return state

   except (json.JSONDecodeError, IOError, Exception) as e:
       print(f"Warning: Could not read/parse adaptive state file. {e}. Resetting.")
       return DEFAULT_STATE

def save_adaptive_state(state: dict, system_key, prev_signature_hex: str):
   """Saves the current state, chaining the previous run's signature hash, and timestamps the phase."""
   
   state['runs_since_last_rotation'] = state.get('runs_since_last_rotation', 0) + 1
   
   # Harmonic Timestamping Primitive
   state['harmonic_phase_stamp'] = (time.time() * HHC['core']) % 1.0 
   
   # Attestation Chain (PoP)
   state['prev_signature_hash'] = hashlib.sha256(prev_signature_hex.encode()).hexdigest()

   hash_bytes = _calculate_state_hash(state)
   state['integrity_hash'] = hash_bytes.hex()
   
   signer = Ed25519Signature.new(system_key)
   signature_bytes = signer.sign(SHA256.new(hash_bytes))
   state['identity_signature'] = signature_bytes.hex()
   
   try:
       with open(STATE_FILE, 'w') as f:
           json.dump(state, f, indent=4)
       
       # Export to PoG Ledger (includes new PAL backend ID)
       ledger_entry = {
           'timestamp': time.time(),
           'node_hash': hashlib.sha256(system_key.public_key().export_key()).hexdigest(),
           'run_count': state['runs_since_last_rotation'],
           'attestation_sig': state['identity_signature'],
           'prev_sig_hash': state['prev_signature_hash'],
           'integrity_hash': state['integrity_hash'],
           'pal_backend': PAL.get_backend_id() 
       }
       
       # New: Save the ledger, which now calculates and commits the Merkle Root
       _save_pog_ledger(ledger_entry)

       print(f"Saved Adaptive State: Jitter {state.get('last_jitter_us', 0.0):.3f} µs. Phase Stamp: {state['harmonic_phase_stamp']:.4f}.")
       
       # Simulate Gossip Consensus check
       print("[INITIATING GOSSIP PROTOCOL...]")
       if _simulate_gossip_consensus(ledger_entry, system_key.public_key()):
           print("GOSSIP COMPLETE: Local Attestation Verified by Mock Peer.")
       else:
           print("GOSSIP COMPLETE: Local Attestation FAILED Mock Peer Verification.")

   except IOError as e:
       print(f"Warning: Could not save adaptive state or ledger file. {e}")


# 2. Harmonic Seed Derivation Function (HSDF) - UNCHANGED
def harmonic_seed(system_id: str) -> bytes:
   """Derives a deterministic key suitable for seeding ChaCha20."""
   ratio = f"{HHC['form']/HHC['energy']:.12f}".encode()
   h_det = hashlib.sha256(system_id.encode() + ratio).digest()
   e_raw = hashlib.sha256(struct.pack("f", xp.random.random())).digest()
   return hashlib.pbkdf2_hmac('sha256', h_det, e_raw, 10000, dklen=32)

# 3. Multi-Frequency Lissajous Superposition Generator (FP16 ACCELERATED) - UNCHANGED
def superposition_key(t: 'xp.ndarray', A=1.0, B=1.0, C=1.0, phi_adjust=(0.0, 0.0, 0.0)) -> 'xp.ndarray':
   """Calculates an 8-bit key array using three-harmonic superposition with FP16 acceleration."""
   f1, f2, f3 = HHC['energy'], HHC['form'], HHC['value']
   
   t_fp = t.astype(FP_TYPE) 
   A_fp = xp.array(A, dtype=FP_TYPE)
   B_fp = xp.array(B, dtype=FP_TYPE)
   C_fp = xp.array(C, dtype=FP_TYPE)
   
   phi1 = xp.array(0.0 + phi_adjust[0], dtype=FP_TYPE)
   phi2 = xp.array(math.pi/4 + phi_adjust[1], dtype=FP_TYPE)
   phi3 = xp.array(math.pi/2 + phi_adjust[2], dtype=FP_TYPE)
   
   x = A_fp * xp.sin(f1 * t_fp + phi1) + B_fp * xp.sin(f2 * t_fp + phi2)
   y = C_fp * xp.sin(f3 * t_fp + phi3) + A_fp * xp.cos(f1 * t_fp + phi1) 
   
   max_amp = A_fp + B_fp 
   normalized_val = ((x + y) + 2 * max_amp) / (4 * max_amp)
   
   return (normalized_val * 255).astype(xp.uint8)

# 5. Encryption Fusion Operator (K_total = C ⊕ P) 
def encrypt_harmonic(plaintext: bytes, system_id: str, adaptive_state: dict) -> tuple[bytes, float, float]:
   """Performs synchronized ChaCha20 encryption with Deterministic Fusion via PAL."""
   start_time = time.perf_counter_ns()
   
   seed = harmonic_seed(system_id)
   cipher = init_chacha(seed)
   
   last_jitter_us = adaptive_state.get('last_jitter_us', 0.0)
   jitter_correction = last_jitter_us * 1e-4 
   phi_adjust = (jitter_correction * 0.1, jitter_correction * 0.5, jitter_correction * 1.0)
   
   stream = cipher.encrypt(plaintext)
   chunks = [stream[i:i + CHUNK_SIZE] for i in range(0, len(stream), CHUNK_SIZE)]
   max_workers = min(THREAD_COUNT, len(chunks)) 

   geo_mix_arrays = []
   
   with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
       futures = [executor.submit(_process_chunk, i, chunk, phi_adjust) for i, chunk in enumerate(chunks)]
       try:
           geo_mix_arrays = [f.result() for f in futures]
       except Exception as e:
           print(f"FATAL HARMONIC FUSION ERROR: {e}")
           return b'', 0.0, 0.0

   PAL.synchronize()

   final_bytes_list = []
   for array in geo_mix_arrays:
       if GPU_MODE:
           final_bytes_list.append(xp.asnumpy(array).tobytes())
       else:
           final_bytes_list.append(array.tobytes())
           
   CIPHERTEXT = b"".join(final_bytes_list)
   
   end_time = time.perf_counter_ns()
   duration_s = (end_time - start_time) / 1_000_000_000.0
   
   if len(plaintext) > 0:
       jitter_us_per_byte = (duration_s * 1_000_000) / len(plaintext)
   else:
       jitter_us_per_byte = 0.0
       
   return CIPHERTEXT, duration_s, jitter_us_per_byte

# 6. Decryption (symmetric operation) - UNCHANGED
def decrypt_harmonic(ciphertext: bytes, system_id: str, adaptive_state: dict) -> tuple[bytes, float, float]:
   """Decryption is identical to encryption due to the symmetric XOR operation, returning time and jitter."""
   return encrypt_harmonic(ciphertext, system_id, adaptive_state)

# 4. ChaCha20 Stream Initialization - UNCHANGED
def init_chacha(seed: bytes):
   key = seed
   nonce = hashlib.sha256(seed).digest()[:12]
   return ChaCha20.new(key=key, nonce=nonce)

# --- ASYNCHRONOUS BATCH RESONANCE HELPER - UNCHANGED ---
def _process_chunk(chunk_index: int, stream_chunk: bytes, phi_adjust: tuple) -> 'xp.ndarray':
   """Processes a single batch (chunk)."""
   chunk_len = len(stream_chunk)
   start_t = chunk_index * CHUNK_SIZE * TIME_INCREMENT
   t_array = xp.arange(chunk_len, dtype=FP_TYPE) * TIME_INCREMENT + start_t
   
   k_geo_array = superposition_key(t_array, phi_adjust=phi_adjust)
   
   if GPU_MODE:
       stream_array = xp.asarray(list(stream_chunk), dtype=xp.uint8)
   else:
       stream_array = xp.frombuffer(stream_chunk, dtype=xp.uint8)
   
   geo_mix_array = stream_array ^ k_geo_array
   
   return geo_mix_array

# 7. CRC32 Integrity Check - UNCHANGED
def calculate_crc32(data: bytes) -> str:
   """Calculates the CRC32 checksum for integrity validation."""
   crc = zlib.crc32(data) & 0xFFFFFFFF
   return f"{crc:08X}"

# Main Operational Block
if __name__ == "__main__":
   
   print(f"--- ASIN-NCEA v1.5: {SYSTEM_ID_V15} ---")
   print(f"PAL Backend: {PAL.get_backend_id()}")
   
   # --- A. System Identity Initialization & State Load ---
   ADAPTIVE_STATE = load_adaptive_state(None) 
   prev_sig_hex_to_chain = ADAPTIVE_STATE.get('identity_signature', '0' * 128)
   runs_count = ADAPTIVE_STATE.get('runs_since_last_rotation', 0)
   
   SYSTEM_KEY = _load_or_generate_identity_keys(runs_count) 
   
   ADAPTIVE_STATE = load_adaptive_state(SYSTEM_KEY)
   initial_jitter = ADAPTIVE_STATE.get('last_jitter_us', 0.0)
   
   RUN_VERIFY = '--verify' in sys.argv
   
   if len(sys.argv) > 1 and sys.argv[1] != '--verify':
       PLAINTEXT = " ".join([arg for arg in sys.argv[1:] if arg != '--verify'])
   else:
       PLAINTEXT = "Merkle Tree Compaction and Ledger Audit complete the integrity model, ensuring the full execution history (PoG Ledger) is cryptographically committed for fast, decentralized verification by peer nodes. " * 30 
       
   PLAINTEXT_BYTES = PLAINTEXT.encode('utf-8')
   
   print("-" * 75)
   print(f"System ID (Anchor): {SYSTEM_ID_V15}")
   print(f"Plaintext Length:   {len(PLAINTEXT_BYTES)} bytes")
   print("-" * 75)

   print(f"[FEEDBACK LOOP]: Phase Correction based on last Jitter of {initial_jitter:.3f} µs.")
   
   # --- B. Encryption and Timing ---
   print("\n[ENCRYPTION: HARDWARE FUSION VIA PAL]")
   CIPHERTEXT, ENC_DURATION, ENC_JITTER = encrypt_harmonic(PLAINTEXT_BYTES, SYSTEM_ID_V15, ADAPTIVE_STATE)
   CRC32_ENCRYPT = calculate_crc32(CIPHERTEXT)
   
   print(f"Output CRC32:        {CRC32_ENCRYPT}")
   print(f"Encryption Time:     {ENC_DURATION:.6f} seconds")
   print(f"Δt Jitter (per byte): {ENC_JITTER:.3f} µs (BACKEND: {PAL.get_backend_id()})")
   
   # --- C. Decryption and Verification ---
   MATCH_INTEGRITY = False
   MATCH_PLAINTEXT = False
   DEC_JITTER = 0.0
   
   if RUN_VERIFY:
       DECRYPTED_BYTES, DEC_DURATION, DEC_JITTER = decrypt_harmonic(CIPHERTEXT, SYSTEM_ID_V15, ADAPTIVE_STATE)
       CRC32_DECRYPT = calculate_crc32(DECRYPTED_BYTES)
       
       MATCH_INTEGRITY = (CRC32_DECRYPT == CRC32_ENCRYPT)
       MATCH_PLAINTEXT = (DECRYPTED_BYTES == PLAINTEXT_BYTES)
       
       print(f"\n[VERIFICATION]: Integrity Match: {MATCH_INTEGRITY}, Plaintext Match: {MATCH_PLAINTEXT}")
   else:
       print("\n[DECRYPTION]: Skipped. Use --verify flag to run decryption roundtrip.")

   # --- D. Update Entropy Continuity State, Gossip, and AUDIT ---
   
   if RUN_VERIFY and ENC_JITTER > 0 and DEC_JITTER > 0:
       new_avg_jitter = (ENC_JITTER + DEC_JITTER) / 2
   else:
       new_avg_jitter = ENC_JITTER
           
   ADAPTIVE_STATE['last_jitter_us'] = new_avg_jitter
   save_adaptive_state(ADAPTIVE_STATE, SYSTEM_KEY, prev_sig_hex_to_chain)

   print("\n--- OPERATIONAL SUMMARY ---")
   
   # Final Merkle Tree Audit
   current_ledger = _load_pog_ledger()
   if audit_pog_ledger(current_ledger):
       print("PROOF-OF-AUDIT: LOCKED. Merkle Commitment Confirmed.")
   else:
       print("PROOF-OF-AUDIT: FAILED. Ledger integrity compromised.")

   if RUN_VERIFY:
       if MATCH_INTEGRITY and MATCH_PLAINTEXT:
           print("STATUS: SUCCESS. Merkle Compaction Layer Stable.")
           print("ARCHIVAL TAG: ASIN_NCEA_v1.5. Audit Core TRUE. Ready for HHC Wallet Integration.")
       else:
           print("STATUS: FAILURE. Cryptography mismatch detected.")
   else:
       print("STATUS: ENCRYPTED. Ready for synchronized transmission.")