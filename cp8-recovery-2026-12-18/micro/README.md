# ACE / ASIN-HHC / CP8 Recovery Package

## Verified result

A newly trained local bootstrap checkpoint has been created from the recovered, redacted project corpus.

- Model: `CP8-ACE-Recovery-Micro-v0.1`
- Parameters: 14,356,224
- Training steps: 80
- Initial loss: 5.468018
- Final loss: 3.022550
- Weight SHA-256: `11297bcb6bd88f3f1436be063efd30711b01258c849e6b1f40cdcb4f71795305`
- Verification: checkpoint load + forward pass PASS

## Evidence boundary

This is **not** the missing historical 124M CP8 checkpoint. The historical binary remains unrecovered. This package is a new, reproducible lineage derived from preserved OpenAI, Gemini, Kimi, ASIN-HHC, CP8, ACE, HOS, glyph, governance, wallet, and token-ecosystem materials.

The model is an E1 local bootstrap. It is not production-ready and has not been independently reproduced.

## Key paths

- `model/CP8-ACE-Recovery-Micro-v0.1/model.safetensors`
- `model/CP8-ACE-Recovery-Micro-v0.1/MODEL_STATUS.json`
- `model/CP8-ACE-Recovery-Micro-v0.1/VERIFICATION.json`
- `corpus/openai_project_recovery_redacted.jsonl`
- `corpus/gemini_gems_redacted.txt`
- `corpus/kimi_session_metadata.json`
- `manifests/RECOVERY_PACKAGE_MANIFEST.json`
- `scripts/train_recovery_micro.py`
- `scripts/verify_recovery_micro.py`
