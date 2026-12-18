#!/usr/bin/env python3
import hashlib

def resonance(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()

if __name__ == "__main__":
    print(resonance(b"CP8-HHC"))
