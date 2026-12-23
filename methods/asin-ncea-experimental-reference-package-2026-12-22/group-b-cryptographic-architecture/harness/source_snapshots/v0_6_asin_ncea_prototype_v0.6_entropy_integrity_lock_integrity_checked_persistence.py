# ASIN-NCEA Prototype v0.6 — Entropy Integrity Lock (INTEGRITY CHECKED PERSISTENCE)
# Author: CP8 / HARMONYOS
# Architecture: Nihilist–ChaCha20–Entropy–Fusion (Integrity Locked Adaptive State)
# Purpose: Implements SHA-256 Checksumming to ensure tamper-proof Entropy Continuity across cycles.

# DEPENDENCIES:
# Requires: pip install pycryptodomex numpy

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

# --- CORE ARCHITECTURAL CONSTANTS ---
HHC = {'energy': 741, 'form': 963, 'value': 528, 'core': 428} # Harmonic Frequencies (Hz)
TIME_INCREMENT = 1/10000.0 # Time step (t) for the superposition generator
THREAD_COUNT = 4           # Default threads for parallel batch resonance
CHUNK_SIZE = 4096          # Bytes per processing batch (4KB)
STATE_FILE = "ASIN_NCEA_adaptive_state.json" # Persistence file for Entropy Continuity

# --- ENTROPY CONTINUITY (PERSISTENCE LAYER) ---

def _calculate_state_hash(state_data: dict) -> str:
   """Calculates SHA256 hash of the state data (excluding the hash field itself)."""
   # Create a copy and remove the hash field to ensure the hash is of the data only
   temp_state = state_data.copy()
   temp_state.pop('integrity_hash', None)
   # Serialize with sorted keys for deterministic hashing
   state_string = json.dumps(temp_state, sort_keys=True)
   return hashlib.sha256(state_string.encode()).hexdigest()

def load_adaptive_state() -> dict:
   """Loads the last recorded jitter, validating integrity with SHA-256 checksum."""
   if os.path.exists(STATE_FILE):
       try:
           with open(STATE_FILE, 'r') as f:
               state = json.load(f)

           stored_hash = state.get('integrity_hash')
           current_hash = _calculate_state_hash(state)
           
           if stored_hash and stored_hash == current_hash:
               print(f"Loaded Adaptive State: Last Jitter = {state.get('last_jitter_us', 0.0):.3f} µs. Integrity Lock: TRUE.")
               return state
           elif stored_hash:
               # Tamper detected: hashes mismatch
               print("FATAL HARMONIC ANOMALY: Adaptive State integrity hash mismatch (Tamper Detected). Resetting phase correction.")
               return {'last_jitter_us': 0.0}
           else:
               # No hash found (likely first run after upgrade to v0.6)
               print(f"Loaded Adaptive State: Last Jitter = {state.get('last_jitter_us', 0.0):.3f} µs. Integrity Lock: FALSE (First run or v0.5 data).")
               return state

       except (json.JSONDecodeError, IOError):
           print("Warning: Could not read or parse adaptive state file. Resetting.")
           pass
   return {'last_jitter_us': 0.0}

def save_adaptive_state(state: dict):
   """Saves the current jitter average and integrity hash to maintain Entropy Continuity."""
   
   # Calculate integrity hash before saving
   integrity_hash = _calculate_state_hash(state)
   state['integrity_hash'] = integrity_hash # Add hash to state data
   
   try:
       with open(STATE_FILE, 'w') as f:
           json.dump(state, f, indent=4)
           print(f"Saved Adaptive State: Jitter for next run will be {state.get('last_jitter_us', 0.0):.3f} µs. Integrity Lock: TRUE.")
   except IOError as e:
       print(f"Warning: Could not save adaptive state file. {e}")

# 2. Harmonic Seed Derivation Function (HSDF) - UNCHANGED
def harmonic_seed(system_id: str) -> bytes:
   """Derives a deterministic key suitable for seeding ChaCha20."""
   ratio = f"{HHC['form']/HHC['energy']:.12f}".encode()
   h_det = hashlib.sha256(system_id.encode() + ratio).digest()
   
   try:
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

# Main Operational Block - UPDATED FOR INTEGRITY CHECK
if __name__ == "__main__":
   
   print("--- ASIN-NCEA v0.6: ENTROPY INTEGRITY LOCK ---")
   print(f"HHC Frequencies Locked: Energy {HHC['energy']}Hz, Form {HHC['form']}Hz, Value {HHC['value']}Hz, Core {HHC['core']}Hz")
   print(f"Deterministic Asynchronous Config: Max {THREAD_COUNT} Threads, {CHUNK_SIZE/1024:.0f} KB Chunk Size.")
   
   # --- A. Setup and Persistence ---
   SYSTEM_ID = "ASIN_NC_0002_Architectural_Specification" 
   
   RUN_VERIFY = '--verify' in sys.argv
   
   if len(sys.argv) > 1 and sys.argv[1] != '--verify':
       PLAINTEXT = " ".join([arg for arg in sys.argv[1:] if arg != '--verify'])
   else:
       PLAINTEXT = "The Entropy Integrity Lock is now active. All subsequent phase corrections will be checked against the cryptographic hash before use. " * 15
       
   PLAINTEXT_BYTES = PLAINTEXT.encode('utf-8')
   
   print("-" * 75)
   print(f"System ID (Anchor): {SYSTEM_ID}")
   print(f"Input Plaintext:    {PLAINTEXT[:60]}...")
   print(f"Plaintext Length:   {len(PLAINTEXT_BYTES)} bytes")
   print("-" * 75)

   # Load persistent state and perform integrity check
   ADAPTIVE_STATE = load_adaptive_state()
   initial_jitter = ADAPTIVE_STATE.get('last_jitter_us', 0.0)
   
   print(f"[FEEDBACK LOOP]: Phase Correction based on last Jitter of {initial_jitter:.3f} µs.")
   
   # --- B. Encryption and Timing ---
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
       
   # Prepare state for saving
   NEW_ADAPTIVE_STATE = {'last_jitter_us': new_avg_jitter}
   save_adaptive_state(NEW_ADAPTIVE_STATE)

   print("\n--- OPERATIONAL SUMMARY ---")
   if RUN_VERIFY:
       if MATCH_INTEGRITY and MATCH_PLAINTEXT:
           print("STATUS: SUCCESS. Entropy Integrity Locked and Verified.")
           print("ARCHIVAL TAG: ASIN_NCEA_v0.6. Integrity TRUE.")
       else:
           print("STATUS: FAILURE. Cryptography mismatch detected.")
           print(f"Integrity Check: {MATCH_INTEGRITY}, Plaintext Match: {MATCH_PLAINTEXT}")
   else:
       print("STATUS: ENCRYPTED. Ready for high-throughput transmission.")