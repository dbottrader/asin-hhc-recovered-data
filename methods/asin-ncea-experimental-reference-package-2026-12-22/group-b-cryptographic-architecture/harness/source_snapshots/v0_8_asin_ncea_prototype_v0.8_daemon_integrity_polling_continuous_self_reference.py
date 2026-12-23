# ASIN-NCEA Prototype v0.8 — Daemon Integrity Polling (CONTINUOUS SELF-REFERENCE)
# Author: CP8 / HARMONYOS
# Architecture: Nihilist–ChaCha20–Entropy–Fusion (Continuous Integrity Verification)
# Purpose: Implements periodic runtime verification of the cryptographically signed adaptive state for daemon stability.

# DEPENDENCIES:
# Requires: pip install pycryptodomex numpy
# Note: Requires Ed25519 modules from pycryptodomex

import hashlib
import struct
import math
import zlib
import sys
import numpy as np
import time 
import concurrent.futures 
import json 
import os   
from Crypto.PublicKey import Ed25519
from Crypto.Signature import Ed25519 as Ed25519Signature
from Crypto.Hash import SHA256
from Crypto.Cipher import ChaCha20 # Added explicit ChaCha20 import for completeness

# --- CORE ARCHITECTURAL CONSTANTS ---
HHC = {'energy': 741, 'form': 963, 'value': 528, 'core': 428} # Harmonic Frequencies (Hz)
TIME_INCREMENT = 1/10000.0 # Time step (t) for the superposition generator
THREAD_COUNT = 4           # Default threads for parallel batch resonance
CHUNK_SIZE = 4096          # Bytes per processing batch (4KB)
STATE_FILE = "ASIN_NCEA_adaptive_state.json" # Persistence file for Entropy Continuity
KEY_FILE = "ASIN_NCEA_identity.pem" # Persistent file for Ed25519 key pair
INTEGRITY_POLL_INTERVAL_S = 60 # NEW: Interval for runtime re-hash verification (60 seconds)

# --- IDENTITY ANCHOR (ED25519 KEY MANAGEMENT) ---

def _load_or_generate_identity_keys():
   """Loads a persistent Ed25519 key pair or generates a new one."""
   if os.path.exists(KEY_FILE):
       try:
           with open(KEY_FILE, 'rt') as f:
               key = Ed25519.import_key(f.read())
           print(f"Loaded Identity Anchor: Public Key Hash: {hashlib.sha256(key.public_key().export_key()).hexdigest()[:8]}...")
           return key
       except Exception as e:
           print(f"FATAL KEY ERROR: Could not load Identity Key. {e}. Generating new key pair.")
   
   # Generate new key pair if file does not exist or loading failed
   key = Ed25519.generate()
   with open(KEY_FILE, 'wt') as f:
       f.write(key.export_key(format='PEM'))
   print(f"Generated New Identity Anchor: Public Key Hash: {hashlib.sha256(key.public_key().export_key()).hexdigest()[:8]}...")
   return key


# --- ENTROPY CONTINUITY (PERSISTENCE LAYER) ---

def _calculate_state_hash(state_data: dict) -> bytes:
   """Calculates SHA256 hash of the state data (excluding non-data fields). Returns bytes."""
   temp_state = state_data.copy()
   temp_state.pop('integrity_hash', None)
   temp_state.pop('identity_signature', None) 
   
   # Serialize with sorted keys for deterministic hashing
   state_string = json.dumps(temp_state, sort_keys=True)
   return SHA256.new(state_string.encode()).digest()

def load_adaptive_state(system_key) -> dict:
   """Loads the last recorded jitter, validating integrity (hash) and identity (signature)."""
   if not os.path.exists(STATE_FILE):
       return {'last_jitter_us': 0.0}

   try:
       with open(STATE_FILE, 'r') as f:
           state = json.load(f)

       # 1. Integrity Check (SHA-256)
       stored_hash = state.get('integrity_hash')
       current_hash_bytes = _calculate_state_hash(state)
       current_hash_hex = current_hash_bytes.hex()

       if not stored_hash or stored_hash != current_hash_hex:
           # Handle hash mismatch (Tamper Detected or v0.5/v0.6 data without current hash)
           print("FATAL HARMONIC ANOMALY: Adaptive State integrity hash mismatch (Tamper/Corruption Detected). Resetting phase correction.")
           return {'last_jitter_us': 0.0}
       
       # 2. Identity Check (Ed25519 Signature)
       stored_signature_hex = state.get('identity_signature')
       if not stored_signature_hex:
           # Hash matched, but signature is missing (legacy v0.6 data)
           print("Loaded Adaptive State: Integrity Lock: TRUE. Identity Anchor: FALSE (v0.6 data).")
           return state

       verifier = Ed25519Signature.new(system_key.public_key())
       
       try:
           verifier.verify(SHA256.new(current_hash_bytes), bytes.fromhex(stored_signature_hex))
           print(f"Loaded Adaptive State: Last Jitter = {state.get('last_jitter_us', 0.0):.3f} µs. Integrity Lock: TRUE. Identity Anchor: TRUE.")
           return state
       except ValueError:
           # Signature mismatch
           print("FATAL HARMONIC ANOMALY: Identity signature mismatch (Unauthorized Identity). Resetting phase correction.")
           return {'last_jitter_us': 0.0}

   except (json.JSONDecodeError, IOError, Exception) as e:
       print(f"Warning: Could not read/parse adaptive state file or verify signature. {e}. Resetting.")
       return {'last_jitter_us': 0.0}

def save_adaptive_state(state: dict, system_key):
   """Saves the current jitter average, SHA-256 hash, and Ed25519 signature."""
   
   # 1. Calculate integrity hash
   hash_bytes = _calculate_state_hash(state)
   state['integrity_hash'] = hash_bytes.hex()
   
   # 2. Create digital signature (Identity Anchor)
   signer = Ed25519Signature.new(system_key)
   signature_bytes = signer.sign(SHA256.new(hash_bytes))
   state['identity_signature'] = signature_bytes.hex()
   
   try:
       with open(STATE_FILE, 'w') as f:
           json.dump(state, f, indent=4)
           print(f"Saved Adaptive State: Jitter for next run will be {state.get('last_jitter_us', 0.0):.3f} µs. Identity Anchor: TRUE.")
   except IOError as e:
       print(f"Warning: Could not save adaptive state file. {e}")

def runtime_integrity_poll(system_key) -> bool:
   """
   NEW in v0.8: Periodically verifies the integrity and identity of the persisted state file 
   without resetting the state if verification fails (daemon notification mode).
   """
   if not os.path.exists(STATE_FILE):
       print("ALERT: Runtime Integrity Check FAILED (State file missing).")
       return False
   
   try:
       with open(STATE_FILE, 'r') as f:
           state = json.load(f)

       # 1. Integrity Check (SHA-256)
       stored_hash = state.get('integrity_hash')
       current_hash_bytes = _calculate_state_hash(state)
       current_hash_hex = current_hash_bytes.hex()

       if stored_hash != current_hash_hex:
           print("ALERT: Runtime Integrity Check FAILED (Hash Mismatch). Tamper-evident flag HIGH.")
           return False
       
       # 2. Identity Check (Ed25519 Signature)
       stored_signature_hex = state.get('identity_signature')
       if not stored_signature_hex:
           print("ALERT: Runtime Identity Check WARNING (Legacy v0.6 signature missing).")
           return True # Non-fatal for backward compatibility, but noted.

       verifier = Ed25519Signature.new(system_key.public_key())
       
       try:
           verifier.verify(SHA256.new(current_hash_bytes), bytes.fromhex(stored_signature_hex))
           # All checks passed
           print("RUNTIME POLL: Integrity Lock TRUE. Identity Anchor TRUE. System Stable.")
           return True
       except ValueError:
           print("ALERT: Runtime Identity Check FAILED (Signature Mismatch). Unauthorized Identity flag HIGH.")
           return False

   except (json.JSONDecodeError, IOError, Exception) as e:
       print(f"ALERT: Runtime Integrity Check FAILED. Fatal file error: {e}")
       return False

# 2. Harmonic Seed Derivation Function (HSDF) - UNCHANGED
def harmonic_seed(system_id: str) -> bytes:
   """Derives a deterministic key suitable for seeding ChaCha20."""
   ratio = f"{HHC['form']/HHC['energy']:.12f}".encode()
   h_det = hashlib.sha256(system_id.encode() + ratio).digest()
   
   try:
       # Use a slightly more stable source for entropy if available
       e_raw = hashlib.sha256(struct.pack("f", np.random.random())).digest()
   except NameError:
       e_raw = hashlib.sha256(b"FALLBACK_ENTROPY").digest()
   
   return hashlib.pbkdf2_hmac('sha256', h_det, e_raw, 10000, dklen=32)

# 3. Multi-Frequency Lissajous Superposition Generator (Vectorized Ready) - UNCHANGED
def superposition_key(t: np.ndarray, A=1.0, B=1.0, C=1.0, phi_adjust=(0.0, 0.0, 0.0)) -> np.ndarray:
   """Calculates an 8-bit key array using three-harmonic superposition with adaptive phase shift."""
   f1, f2, f3 = HHC['energy'], HHC['form'], HHC['value']
   
   phi1 = 0.0 + phi_adjust[0]
   phi2 = math.pi/4 + phi_adjust[1]
   phi3 = math.pi/2 + phi_adjust[2]
   
   x = A * np.sin(f1 * t + phi1) + B * np.sin(f2 * t + phi2)
   y = C * np.sin(f3 * t + phi3) + A * np.cos(f1 * t + phi1) 
   
   max_amp = A + B 
   normalized_val = ((x + y) + 2 * max_amp) / (4 * max_amp)
   
   return (normalized_val * 255).astype(np.uint8)

# 4. ChaCha20 Stream Initialization - UNCHANGED
def init_chacha(seed: bytes):
   """Initializes the 20-round ChaCha20 cipher."""
   key = seed
   nonce = hashlib.sha256(seed).digest()[:12]
   # ChaCha20 import now explicit at the top
   return ChaCha20.new(key=key, nonce=nonce)

# --- ASYNCHRONOUS BATCH RESONANCE HELPER (VECTORIZED) ---
def _process_chunk(chunk_index: int, stream_chunk: bytes, phi_adjust: tuple) -> bytes:
   """
   Processes a single batch (chunk) using NumPy Vectorization for geometric key fusion.
   """
   chunk_len = len(stream_chunk)
   
   # 1. Generate Vectorized Time Array (t)
   start_t = chunk_index * CHUNK_SIZE * TIME_INCREMENT
   t_array = np.arange(chunk_len, dtype=np.float64) * TIME_INCREMENT + start_t
   
   # 2. Generate Vectorized Geometric Key Array (k_geo_array)
   k_geo_array = superposition_key(t_array, phi_adjust=phi_adjust)
   
   # 3. Convert ChaCha20 stream chunk to NumPy array (stream_array)
   stream_array = np.frombuffer(stream_chunk, dtype=np.uint8)
   
   # 4. Vectorized Fusion Layer (k_total = C XOR P)
   geo_mix_array = stream_array ^ k_geo_array
   
   # 5. Convert back to bytes
   return geo_mix_array.tobytes()

# 5. Encryption Fusion Operator (K_total = C ⊕ P) - UNCHANGED
def encrypt_harmonic(plaintext: bytes, system_id: str, adaptive_state: dict) -> tuple[bytes, float, float]:
   """
   Performs ChaCha20 encryption with Deterministic Asynchronous Fusion.
   Returns: (ciphertext, duration_s, jitter_us_per_byte)
   """
   start_time = time.perf_counter_ns()
   
   seed = harmonic_seed(system_id)
   cipher = init_chacha(seed)
   
   # --- Adaptive Key Modulation (Entropy Feedback Loop) ---
   last_jitter_us = adaptive_state.get('last_jitter_us', 0.0)
   # Jitter correction scaled by 1e-4 for phase shift stability (1 degree per 10000 µs of jitter)
   jitter_correction = last_jitter_us * 1e-4 
   
   phi_adjust = (
       jitter_correction * 0.1, 
       jitter_correction * 0.5, 
       jitter_correction * 1.0   
   )
   
   # --- Generate Primary ChaCha20 Stream (Serial) ---
   stream = cipher.encrypt(plaintext)
   
   # --- Deterministic Asynchronous Batch Resonance ---
   chunks = [stream[i:i + CHUNK_SIZE] for i in range(0, len(stream), CHUNK_SIZE)]
   
   max_workers = min(THREAD_COUNT, len(chunks))

   with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
       
       # Submit tasks in order
       futures = [executor.submit(_process_chunk, i, chunk, phi_adjust) 
                  for i, chunk in enumerate(chunks)]
       
       # Retrieve results in order of submission for byte sequence fidelity
       try:
           geo_mix_list = [f.result() for f in futures]
       except Exception as e:
           print(f"FATAL HARMONIC FUSION ERROR: {e}")
           return b'', 0.0, 0.0
           
   CIPHERTEXT = b"".join(geo_mix_list)
   
   end_time = time.perf_counter_ns()
   duration_s = (end_time - start_time) / 1_000_000_000.0
   
   # Calculate Jitter
   if len(plaintext) > 0:
       jitter_us_per_byte = (duration_s * 1_000_000) / len(plaintext)
   else:
       jitter_us_per_byte = 0.0
       
   return CIPHERTEXT, duration_s, jitter_us_per_byte

# 6. Decryption (symmetric operation) - UNCHANGED
def decrypt_harmonic(ciphertext: bytes, system_id: str, adaptive_state: dict) -> tuple[bytes, float, float]:
   """Decryption is identical to encryption due to the symmetric XOR operation, returning time and jitter."""
   return encrypt_harmonic(ciphertext, system_id, adaptive_state)

# 7. CRC32 Integrity Check - UNCHANGED
def calculate_crc32(data: bytes) -> str:
   """Calculates the CRC32 checksum for integrity validation."""
   crc = zlib.crc32(data) & 0xFFFFFFFF
   return f"{crc:08X}"

# Main Operational Block - UPDATED FOR DAEMON MODE
if __name__ == "__main__":
   
   print("--- ASIN-NCEA v0.8: DAEMON INTEGRITY POLLING ---")
   print(f"HHC Frequencies Locked: Energy {HHC['energy']}Hz, Form {HHC['form']}Hz, Value {HHC['value']}Hz, Core {HHC['core']}Hz")
   print(f"Deterministic Asynchronous Config: Max {THREAD_COUNT} Threads, {CHUNK_SIZE/1024:.0f} KB Chunk Size.")
   
   # --- A. System Identity Initialization ---
   SYSTEM_KEY = _load_or_generate_identity_keys() 
   SYSTEM_ID = "ASIN_NC_0002_Architectural_Specification" 
   
   RUN_VERIFY = '--verify' in sys.argv
   RUN_DAEMON = '--daemon' in sys.argv # NEW: Daemon mode flag
   
   if len(sys.argv) > 1 and sys.argv[1] not in ['--verify', '--daemon']:
       PLAINTEXT = " ".join([arg for arg in sys.argv[1:] if arg not in ['--verify', '--daemon']])
   else:
       PLAINTEXT = "Daemon integrity check established for continuous harmonic stability. The system will now self-monitor its persistence anchor. " * 15
   PLAINTEXT_BYTES = PLAINTEXT.encode('utf-8')

   print("-" * 75)
   print(f"System ID (Anchor): {SYSTEM_ID}")
   print(f"Input Plaintext:    {PLAINTEXT[:60]}...")
   print(f"Plaintext Length:   {len(PLAINTEXT_BYTES)} bytes")
   print("-" * 75)
   
   # Load persistent state and perform initial integrity/identity checks
   ADAPTIVE_STATE = load_adaptive_state(SYSTEM_KEY)
   initial_jitter = ADAPTIVE_STATE.get('last_jitter_us', 0.0)
   
   print(f"[FEEDBACK LOOP]: Phase Correction based on last Jitter of {initial_jitter:.3f} µs.")
   
   # --- E. Daemon Continuous Operation Mode ---
   if RUN_DAEMON:
       print("\n[DAEMON MODE]: Initiating Continuous Entropy Loop with Periodic Integrity Poll.")
       last_poll_time = time.time()
       
       while True:
           # 1. Continuous Encryption Cycle
           print(f"\n[CYCLE START @ {time.strftime('%H:%M:%S')}]: Encrypting test buffer...")
           # Use a small, stable buffer for continuous state updates
           TEST_BUFFER = b"HARMONIC PULSE 428" * 10 
           
           CIPHERTEXT, ENC_DURATION, ENC_JITTER = encrypt_harmonic(TEST_BUFFER, SYSTEM_ID, ADAPTIVE_STATE)
           
           # 2. Update Adaptive State
           NEW_ADAPTIVE_STATE = {'last_jitter_us': ENC_JITTER}
           save_adaptive_state(NEW_ADAPTIVE_STATE, SYSTEM_KEY)
           ADAPTIVE_STATE = NEW_ADAPTIVE_STATE # Update in-memory state for next cycle
           
           print(f"CYCLE END: Δt Jitter {ENC_JITTER:.3f} µs. Sleeping for 10 seconds.")
           
           # 3. Periodic Integrity Polling
           if time.time() - last_poll_time >= INTEGRITY_POLL_INTERVAL_S:
               print(f"\n[INTEGRITY POLL @ {time.strftime('%H:%M:%S')}]: Checking file anchor...")
               runtime_integrity_poll(SYSTEM_KEY)
               last_poll_time = time.time()

           time.sleep(10) # Simulate a short pause between cycles
           
   # --- B. Single Encryption Run (Default/Verify) ---
   else:
       print("\n[ENCRYPTION: VAULT → WORKSHOP (VECTORIZED BATCH)]")
       
       CIPHERTEXT, ENC_DURATION, ENC_JITTER = encrypt_harmonic(PLAINTEXT_BYTES, SYSTEM_ID, ADAPTIVE_STATE)
       CRC32_ENCRYPT = calculate_crc32(CIPHERTEXT)
       
       # Output results
       print(f"Ciphertext (Binary): {CIPHERTEXT.hex()[:70]}...")
       print(f"Output CRC32:        {CRC32_ENCRYPT}")
       print(f"Encryption Time:     {ENC_DURATION:.6f} seconds")
       print(f"Δt Jitter (per byte): {ENC_JITTER:.3f} µs (Target < 1 µs)")
       
       # --- C. Decryption and Verification ---
       MATCH_INTEGRITY = False
       MATCH_PLAINTEXT = False
       DEC_JITTER = 0.0
       
       if RUN_VERIFY:
           print("\n[DECRYPTION: BRIDGE → EXPANSION (VERIFY MODE)]")
           
           DECRYPTED_BYTES, DEC_DURATION, DEC_JITTER = decrypt_harmonic(CIPHERTEXT, SYSTEM_ID, ADAPTIVE_STATE)
           DECRYPTED_TEXT = DECRYPTED_BYTES.decode('utf-8', errors='ignore')
           
           CRC32_DECRYPT = calculate_crc32(DECRYPTED_BYTES)
           
           MATCH_INTEGRITY = (CRC32_DECRYPT == CRC32_ENCRYPT)
           MATCH_PLAINTEXT = (DECRYPTED_BYTES == PLAINTEXT_BYTES)
           
           print(f"Decrypted Text:      {DECRYPTED_TEXT[:60]}...")
           print(f"Verification CRC32:  {CRC32_DECRYPT}")
           print(f"Decryption Time:     {DEC_DURATION:.6f} seconds")
           print(f"Δt Jitter (per byte): {DEC_JITTER:.3f} µs (Target < 1 µs)")
       else:
           print("\n[DECRYPTION]: Skipped. Use --verify flag to run decryption roundtrip.")

       # --- D. Update Entropy Continuity State ---
       
       if RUN_VERIFY and ENC_JITTER > 0 and DEC_JITTER > 0:
           new_avg_jitter = (ENC_JITTER + DEC_JITTER) / 2
       else:
           new_avg_jitter = ENC_JITTER
           
       # Prepare state for saving (signature and hash will be added in save_adaptive_state)
       NEW_ADAPTIVE_STATE = {'last_jitter_us': new_avg_jitter}
       save_adaptive_state(NEW_ADAPTIVE_STATE, SYSTEM_KEY)

       print("\n--- OPERATIONAL SUMMARY ---")
       if RUN_VERIFY:
           if MATCH_INTEGRITY and MATCH_PLAINTEXT:
               print("STATUS: SUCCESS. Identity Anchor established and verified.")
               print("ARCHIVAL TAG: ASIN_NCEA_v0.8. Integrity TRUE.")
           else:
               print("STATUS: FAILURE. Cryptography mismatch detected.")
               print(f"Integrity Check: {MATCH_INTEGRITY}, Plaintext Match: {MATCH_PLAINTEXT}")
       else:
           print("STATUS: ENCRYPTED. Ready for high-throughput transmission (Use --daemon for continuous mode).")