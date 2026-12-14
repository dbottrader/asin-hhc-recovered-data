# ASIN-HHC Preservation Mirror (public-safe subset, 2026-12-14)
MIT. Sales 0, settled 1, ledger seq 806.
Survival tarball (local, NOT public as-is): asin-hhc-survival-2026-12-14.tar.gz sha256 713a955c2b1ed1701c76f892799f7799b52cf5a94818bddea3053421a13eb9aa, 124M, 15792 files.
Excluded from public mirror: node_modules, xmedia OCR, hidden_files, pairing/private/META/NEGOTIATION files, drafts.
Rebuild $0: clone this repo, run tools/ingest.py, replay ledger 1-806 vs head 03c6dc1b9836ce3da3699d25850b7a39ec71aa65f62eefea0cf5ab334fff7521, verify Celo registry 0xc8392E2523a8e425DcAB98DD28d33a4C0B8CcDEd on celoscan, rehost static export.
Fallback doors if asin-hhc.org lapses: github.com/dbottrader/asin-hhc-recovered-data, huggingface.co/Denniscp8222, asinhhc.substack.com, karmahq.org/project/asin-hhc.
