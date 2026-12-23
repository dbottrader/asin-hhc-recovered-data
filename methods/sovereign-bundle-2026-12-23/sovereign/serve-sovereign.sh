#!/bin/bash
# Sovereign seat standup (bundle version): ensure a local Ollama endpoint is up
# and the CP8-ACE-3B sovereign model is registered from the bundled weights.
# Non-interactive. Exit codes: 0 = seat up; 3 = ollama missing; 4 = weights missing.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
export OLLAMA_HOST="${OLLAMA_HOST:-127.0.0.1:11434}"
GGUF="$HERE/model/cp8-ace-3b-proof-Q4_K_M.gguf"
GGUF_SHA="c7bfe4b63bcd06e6076da4f70dec661fadc2e304e3849d8dc8975e6186d3c2a7"

if ! command -v ollama >/dev/null 2>&1; then
  echo "sovereign: ollama missing — installing via the official open-source install (ollama.com)…"
  curl -fsSL https://ollama.com/install.sh | sh || { echo "sovereign: ollama install FAILED — seat NOT_RUN"; exit 3; }
fi
command -v ollama >/dev/null 2>&1 || { echo "sovereign: ollama still not on PATH after install — seat NOT_RUN"; exit 3; }
if [ ! -f "$GGUF" ]; then
  echo "sovereign: weights missing — fetching from the published route (HF model repo Denniscp8222/CP8-ACE-3B-Proof-v0.1)…"
  mkdir -p "$(dirname "$GGUF")"
  curl -fL --retry 3 -o "$GGUF.tmp" "https://huggingface.co/Denniscp8222/CP8-ACE-3B-Proof-v0.1/resolve/main/cp8-ace-3b-proof-Q4_K_M.gguf" || { echo "sovereign: weights download FAILED — seat NOT_RUN"; exit 4; }
  mv "$GGUF.tmp" "$GGUF"
fi
echo "sovereign: verifying weights sha256…"
ACTUAL="$(sha256sum "$GGUF" | awk '{print $1}')"
[ "$ACTUAL" = "$GGUF_SHA" ] || { echo "sovereign: weights sha256 MISMATCH ($ACTUAL) — refusing to load"; exit 5; }

if ! curl -sS -m 5 "http://$OLLAMA_HOST/api/version" >/dev/null 2>&1; then
  nohup ollama serve >> "$HERE/ollama-serve.log" 2>&1 &
  for i in $(seq 1 30); do curl -sS -m 2 "http://$OLLAMA_HOST/api/version" >/dev/null 2>&1 && break; sleep 1; done
fi
if ollama list | grep -q '^cp8-ace-3b-sovereign'; then
  echo "sovereign: model already registered"
else
  (cd "$HERE" && ollama create cp8-ace-3b-sovereign -f Modelfile.cp8ace3b)
fi
echo "sovereign endpoint OK: $(curl -sS -m 5 "http://$OLLAMA_HOST/api/version")"
ollama list | grep '^cp8-ace-3b-sovereign' || true
