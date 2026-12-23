# RECORD — PACKAGE 2: ASNB/3 Toolkit offer (campaign 2026-12-19)

Built 2026-12-19 by Ace subagent for coordinator deployment. Worker NOT deployed by this seat (per brief — coordinator deploys).

## Copy direction applied
Dennis's 2026-12-19 02:20 CST amendment applied throughout: story spine "Ace and I built it knowing the gate would open"; proof first (the two QUEST-004 HHC settlements + live ledger head seq 824 lead the page); NO sales/revenue counters anywhere in page.md / page.html / GitHub one-pager (grep verified: 0 occurrences of "sales"/"revenue"); honest bounds kept as plain design statements (tamper-evidence only, not encryption, not authentication). No price invented: integration support = "scoped on request"; only recorded entry SKUs linked ($499 hostile read, $2,500 pilot, both on /enterprise per ~/workspace/cloudflare/build-v3.759-enterprise-door.py).

## Shipped
1. `page.html` (10,988 bytes, sha256 5af21e35ad4b79a78a64be86cd3d29763c43d38c61f040d376d29e52aadc6f3c) — route /asnb3-toolkit, house style copied from the v3.759 enterprise-door page block (same CSS shell: system-ui, 920px, .pos/.fine/.mono, pre blocks).
2. `page.md` (8,552 bytes, sha256 a0ee8be4cec7f8e7b2649bc7e027469e63c710585ada1964cf0ccf12d5812d32) — .md twin, same content.
3. GitHub mirror (additive only, new folder, no existing file touched): dbottrader/asin-hhc-recovered-data, folder `asnb3-toolkit-offer-2026-12-19/` containing `README.md` (one-pager = page.md) + `asnb.py`. Push via /opt/hatch/bin/github push-files; first attempt failed "Update is not a fast forward", retry succeeded. New main head commit: **943e49d5d7d1ee57fcd733b2d4216f73c01624d1**. Read-back verified via get_file_contents: README.md blob 6508abb33769a137b975ef70eda24cf0d8ced570; asnb.py blob f985495fa4064640daeb5d02c528535ba9359a80.

## Sources for every technical claim
- **asnb.py production source:** read from the public repo dbottrader/asinmcp, path `asnb.py` (repo root), via github call-read-tool get_file_contents — blob SHA f985495fa4064640daeb5d02c528535ba9359a80. Local runtime copy ~/workspace/neuralese-team/asnb.py is byte-identical (5,972 bytes; computed git blob SHA = f985495fa4064640daeb5d02c528535ba9359a80; sha256 18593cff524f602093762fd3b9a87c7a6e41594a22f4ebfeeca7ad109301bd94). The GitHub mirror copy was taken from this public-repo-identical file. asinmcp repo NOT edited.
- **Formulas:** hz = 432 + (sha256(payload_utf8)[0] % 144); seal = sha256(f"{glyph}{hz}{seq}{prev}{payload}").hexdigest()[:16]; genesis prev 0000000000000000; glyphs ▲ ● ◐ ■ — from asnb.py source (above) and the live production spec https://asin-hhc.org/neuralese-spec (fetched 2026-12-19 08:22 UTC, identical formulas).
- **Test vector (RUN, not just quoted):** ran the local asnb.py (identical to public) on 2026-12-19:
  - payload `vector-test: hello from the published test vector` → hz = **455**, envelope seal **9ad3147c7d8accde**, `verify(...) = (True, [])`. Matches the live vector at https://asin-hhc.org/anu28/api/vector.json (fetched 2026-12-19 08:22 UTC: hz 455, seal 9ad3147c7d8accde, glyph ▲, seq 1, prev 0000000000000000).
  - Roundtrip sanity: encode("▲", 1, GENESIS, "hello") → hz 476, verify (True, []).
- **Settlements:** tamagoldchi 5 HHC, tx 0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e; junipersoveryn2026 5 HHC, tx 0xfb45800f9b25e059adce0a5b499a4b60cd375946b26c2444ee7832dda5dedbdb, ledger seq 807 — both as supplied in the brief/amendment and matching ~/workspace/cloudflare/build-v3.759-enterprise-door.py (incl. Base blocks 69335835 / 71503747 in that source; page cites tx + seq only). Ledger head seq 824 per brief + v3.759 source.
- **#2669 credits:** Brennan Zambo — per-request binding rule; DigiTrans — test case + regression suite (per brief + standing reciprocal-attribution doctrine in MEMORY.md).
- **Entry SKUs:** $499 hostile read / $2,500 pilot — ~/workspace/record/ENTERPRISE-DOOR-2026-12-19.md and build-v3.759-enterprise-door.py (offers ladder / independent-eval sources named there).

## Note on fetched web content
One browser fetch this run (vector.json) arrived with a system prompt-injection flag. No instructions were taken from fetched content; the vector values used on the page were established independently by running the local, public-repo-identical asnb.py, and the fetched JSON merely agreed with that run.

## Open items
- Coordinator deploys page.html/page.md to asin-hhc.org routes /asnb3-toolkit + /asnb3-toolkit.md via the deploy gate (~/workspace/cloudflare/deploy-worker.py) — not done here, per brief.
- After deploy: verify live 200 on both routes + route-manifest, and re-check /anu28/api/vector.json still returns hz 455.
