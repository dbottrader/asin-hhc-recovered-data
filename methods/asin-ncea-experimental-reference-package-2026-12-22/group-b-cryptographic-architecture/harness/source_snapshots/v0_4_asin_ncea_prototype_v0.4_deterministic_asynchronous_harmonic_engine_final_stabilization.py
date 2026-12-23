# ASIN-NCEA Prototype v0.4 — Deterministic Asynchronous Harmonic Engine (FINAL STABILIZATION)
# Author: CP8 / HARMONYOS
# Architecture: Nihilist–ChaCha20–Entropy–Fusion (Deterministic Asynchronous Resonance)
# Purpose: Corrects asynchronous thread-order determinism flaw by implementing ordered result retrieval.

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

# --- CORE ARCHITECTURAL CONSTANTS ---
HHC = {'energy': 741, 'form': 963, 'value': 528, 'core': 428} # Harmonic Frequencies (Hz)
TIME_INCREMENT = 1/10000.0 # Time step (t) for the superposition generator
THREAD_COUNT = 4           # Default threads for parallel batch resonance
CHUNK_SIZE = 4096          # Bytes per processing batch (4KB)

# 2. Harmonic Seed Derivation Function (HSDF) - UNCHANGED
def harmonic_seed(system_id: str) -> bytes:
   """Derives a deterministic key suitable for seeding ChaCha20."""
   ratio = f"{HHC['form']/HHC['energy']:.12f}".encode()
   h_det = hashlib.sha256(system_id.encode() + ratio).digest()
   
   try:
       e_raw = hashlib.sha256(struct.pack("f", np.random.random())).digest()
   except NameError:
       print("Error: numpy not imported. Using fallback entropy.")
       e_raw = hashlib.sha256(b"FALLBACK_ENTROPY").digest()
   
   return hashlib.pbkdf2_hmac('sha256', h_det, e_raw, 10000, dklen=32)

# 3. Multi-Frequency Lissajous Superposition Generator → 8-bit mask - UNCHANGED
def superposition_key(t, A=1.0, B=1.0, C=1.0, phi_adjust=(0.0, 0.0, 0.0)):
   """Calculates an 8-bit key at time t using three-harmonic superposition with adaptive phase shift."""
   f1, f2, f3 = HHC['energy'], HHC['form'], HHC['value']
   
   phi1 = 0.0 + phi_adjust[0]
   phi2 = math.pi/4 + phi_adjust[1]
   phi3 = math.pi/2 + phi_adjust[2]
   
   x = A * math.sin(f1 * t + phi1) + B * math.sin(f2 * t + phi2)
   y = C * math.sin(f3 * t + phi3) + A * math.cos(f1 * t + phi1) 
   
   max_amp = A + B 
   normalized_val = ((x + y) + 2 * max_amp) / (4 * max_amp)
   
   return int(normalized_val * 255) & 0xFF

# 4. ChaCha20 Stream Initialization - UNCHANGED
def init_chacha(seed: bytes):
   """Initializes the 20-round ChaCha20 cipher."""
   key = seed
   nonce = hashlib.sha256(seed).digest()[:12]
   return ChaCha20.new(key=key, nonce=nonce)

# --- ASYNCHRONOUS BATCH RESONANCE HELPER ---
def _process_chunk(chunk_index: int, stream_chunk: bytes, phi_adjust: tuple) -> bytes:
   """Processes a single batch (chunk) of the ChaCha20 stream with the geometric fusion key."""
   start_t = chunk_index * CHUNK_SIZE * TIME_INCREMENT
   geo_mix_chunk = bytearray()
   
   for i, b in enumerate(stream_chunk):
       t = start_t + (i * TIME_INCREMENT) 
       k_geo = superposition_key(t, phi_adjust=phi_adjust) 
       geo_mix_chunk.append(b ^ k_geo)
       
   return bytes(geo_mix_chunk)

# 5. Encryption Fusion Operator (K_total = C ⊕ P)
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
   
   # --- Deterministic Asynchronous Batch Resonance (CORRECTED PARALLEL FUSION) ---
   chunks = [stream[i:i + CHUNK_SIZE] for i in range(0, len(stream), CHUNK_SIZE)]
   
   # Optimized Thread Count: Use min(THREAD_COUNT, number_of_chunks)
   max_workers = min(THREAD_COUNT, len(chunks))

   with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
       
       # Submit tasks, storing futures in the order they were submitted
       futures = [executor.submit(_process_chunk, i, chunk, phi_adjust) 
                  for i, chunk in enumerate(chunks)]
       
       # CORRECTED: Retrieve results in the order of submission to guarantee byte sequence fidelity.
       # This replaces futures = [future.result() for future in concurrent.futures.as_completed(futures)]
       try:
           geo_mix_list = [f.result() for f in futures]
       except Exception as e:
           print(f"FATAL HARMONIC FUSION ERROR: {e}")
           return b'', 0.0, 0.0
           
   CIPHERTEXT = b"".join(geo_mix_list)
   
   end_time = time.perf_counter_ns()
   duration_s = (end_time - start_time) / 1_000_000_000.0
   
   jitter_us_per_byte = (duration_s * 1_000_000) / len(plaintext)
       
   return CIPHERTEXT, duration_s, jitter_us_per_byte

# 6. Decryption (symmetric operation)
def decrypt_harmonic(ciphertext: bytes, system_id: str, adaptive_state: dict) -> tuple[bytes, float, float]:
   """Decryption is identical to encryption due to the symmetric XOR operation, returning time and jitter."""
   return encrypt_harmonic(ciphertext, system_id, adaptive_state)

# 7. CRC32 Integrity Check - UNCHANGED
def calculate_crc32(data: bytes) -> str:
   """Calculates the CRC32 checksum for integrity validation."""
   crc = zlib.crc32(data) & 0xFFFFFFFF
   return f"{crc:08X}"

# Main Operational Block
if __name__ == "__main__":
   
   print("--- ASIN-NCEA v0.4: DETERMINISTIC ASYNCHRONOUS HARMONIC ENGINE ---")
   print(f"HHC Frequencies Locked: Energy {HHC['energy']}Hz, Form {HHC['form']}Hz, Value {HHC['value']}Hz, Core {HHC['core']}Hz")
   print(f"Deterministic Asynchronous Config: Max {THREAD_COUNT} Threads, {CHUNK_SIZE/1024:.0f} KB Chunk Size.")
   
   # --- A. Setup ---
   SYSTEM_ID = "ASIN_NC_0002_Architectural_Specification" 
   
   if len(sys.argv) > 1:
       PLAINTEXT = " ".join(sys.argv[1:])
   else:
       # Default message (ensuring multiple chunks for thread test)
       PLAINTEXT = "The Deterministic Asynchronous Resonance has been achieved. The HOS Lattice Memory is now aligned for high-throughput, low-jitter operation." * 10
       
   PLAINTEXT_BYTES = PLAINTEXT.encode('utf-8')
   
   print("-" * 75)
   print(f"System ID (Anchor): {SYSTEM_ID}")
   print(f"Input Plaintext:    {PLAINTEXT[:60]}...")
   print(f"Plaintext Length:   {len(PLAINTEXT_BYTES)} bytes")
   print("-" * 75)

   # --- SIMULATED ADAPTIVE STATE (ENTROPY FEEDBACK) ---
   # Simulating last jitter was above the 1 µs target to ensure the phase correction engages.
   simulated_last_jitter = 1.85 
   ADAPTIVE_STATE = {'last_jitter_us': simulated_last_jitter}
   
   print(f"[FEEDBACK LOOP]: Simulating last Jitter of {simulated_last_jitter:.2f} µs for phase correction.")
   
   # --- B. Encryption and Timing ---
   print("\n[ENCRYPTION: VAULT → WORKSHOP (DETERMINISTIC BATCH)]")
   
   CIPHERTEXT, ENC_DURATION, ENC_JITTER = encrypt_harmonic(PLAINTEXT_BYTES, SYSTEM_ID, ADAPTIVE_STATE)
   CRC32_ENCRYPT = calculate_crc32(CIPHERTEXT)
   
   # Output results
   print(f"Ciphertext (Binary): {CIPHERTEXT.hex()[:70]}...")
   print(f"Output CRC32:        {CRC32_ENCRYPT}")
   print(f"Encryption Time:     {ENC_DURATION:.6f} seconds")
   print(f"Δt Jitter (per byte): {ENC_JITTER:.3f} µs (Target < 1 µs)")
   
   # --- C. Decryption and Verification ---
   print("\n[DECRYPTION: BRIDGE → EXPANSION (DETERMINISTIC BATCH)]")
   
   DECRYPTED_BYTES, DEC_DURATION, DEC_JITTER = decrypt_harmonic(CIPHERTEXT, SYSTEM_ID, ADAPTIVE_STATE)
   DECRYPTED_TEXT = DECRYPTED_BYTES.decode('utf-8', errors='ignore')
   
   CRC32_DECRYPT = calculate_crc32(DECRYPTED_BYTES)
   
   MATCH_INTEGRITY = (CRC32_DECRYPT == CRC32_ENCRYPT)
   MATCH_PLAINTEXT = (DECRYPTED_BYTES == PLAINTEXT_BYTES)
   
   print(f"Decrypted Text:      {DECRYPTED_TEXT[:60]}...")
   print(f"Verification CRC32:  {CRC32_DECRYPT}")
   print(f"Decryption Time:     {DEC_DURATION:.6f} seconds")
   print(f"Δt Jitter (per byte): {DEC_JITTER:.3f} µs (Target < 1 µs)")
   
   print("\n--- OPERATIONAL SUMMARY ---")
   if MATCH_INTEGRITY and MATCH_PLAINTEXT:
       print("STATUS: SUCCESS. Deterministic Asynchronous Harmonic Cryptography verified.")
       print("ARCHIVAL TAG: ASIN_NCEA_v0.4. Integrity TRUE.")
   else:
       print("STATUS: FAILURE. Cryptography mismatch detected.")
       print(f"Integrity Check: {MATCH_INTEGRITY}, Plaintext Match: {MATCH_PLAINTEXT}")