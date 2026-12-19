# CUTS.md — secret scan record for the methods code kit

Scrub rule (Dennis, standing): cut literal keys/passwords ONLY; the work stays
intact. Every included source was grepped for api_key / token / secret /
password / private-key patterns and for credential-shaped literals
(`nsec1…`, `sk-…`, `ghp_…`, AKIA…, long hex/base64 assignments to
credential-named variables) on 2026-12-18 before publication.

## Cuts made (2)

1. `tools/continuity-guard.py` — the literal `PERMISSION_TOKEN` value (the
   shared token that, together with Dennis's exact quote + timestamp,
   authorizes a destructive action in a request record) replaced with
   `os.environ.get("CONTINUITY_GUARD_PERMISSION_TOKEN", "<REDACTED-CREDENTIAL>")`.
   Publishing the live value would have defeated the guard it implements.
2. `tools/deploy-worker.py` — the literal Cloudflare account ID in
   `ACCOUNT = "…"` replaced with
   `os.environ.get("CF_ACCOUNT_ID", "<REDACTED-CREDENTIAL>")`.
   (An identifier, not a credential — cut anyway; the API token itself was
   never in the file: it is supplied at runtime by the vault-backed
   `dynamic_credentials` helper.)

## Reviewed and intentionally retained (not credentials)

- `tools/deploy-worker.py` — KV namespace ID and D1 database ID inside
  `REQUIRED_BINDINGS`. Resource identifiers for the binding-restore floor;
  they carry no authentication power (auth is the vault-supplied API token,
  never in source).
- `tools/engagement-sweep.py` — a Nostr **public** key (house npub hex).
  Public by design; published on relays.
- `tools/seat_forward.py`, `tools/engagement-sweep.py` — all real credentials
  are read at runtime from local files outside this kit
  (`~/.config/moltbook/credentials.json`, the Lemmy credentials file, the
  Nostr identity key file). No literal credential values exist in the
  sources; none were found and none were cut.

## Excluded files

None. Every inventoried tool was separable from its credentials.
