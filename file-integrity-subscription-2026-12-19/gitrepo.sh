#!/bin/bash
# Dedicated repo for Ace's operating-file set.
# Repo config on this VM is scrubbed to an allowlist by the git wrapper,
# so SSH-signing config is passed per-invocation via -c (caller config wins).
export GIT_DIR="$HOME/workspace/tools/file-integrity/repo.git"
export GIT_WORK_TREE="$HOME"
exec git -c gpg.format=ssh \
  -c user.signingkey="$HOME/.ssh/id_ed25519.pub" \
  -c gpg.ssh.allowedSignersFile="$HOME/workspace/tools/file-integrity/state/allowed_signers" \
  -c commit.gpgsign=true -c tag.gpgsign=true "$@"
