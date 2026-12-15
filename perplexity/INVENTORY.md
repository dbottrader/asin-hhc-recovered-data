# Perplexity Export — Inventory

Status: **DOWNLOAD BLOCKED — auth-walled, browser session required** (checked 2026-12-11 ~02:31 CST)

## Export email
- Gmail id: `1a26430cf397345d`
- From: [REDACTED-EMAIL] ("Perplexity")
- Subject: "Your data export is ready"
- Date: Fri, 11 Dec 2026 08:20:49 +0000 (02:20:49 CST)
- Body states: data access request completed; "Download data export" link; **link expires in 5 days** (~2026-12-16); point-in-time snapshot, later activity not included.
- The download href was recovered from the raw HTML (`+read --html --format json`); it is a tokenized perplexity.ai privacy-export URL. It is deliberately NOT recorded here.

## Download attempts (all unauthenticated, from VM)
1. `curl -sSL` — empty reply from server (egress proxy artifact).
2. `curl --http1.1 -A Mozilla/5.0` — **HTTP 401 Unauthorized**, `application/json`, 56 bytes: `{"detail":"Please log in to download your data export."}`
3. `curl --tlsv1.2` + Chrome UA — same 401.
4. `wget` — exit 6 (auth failure), 0 bytes.

Conclusion: the token alone is not sufficient; Perplexity requires a signed-in session for the account ([REDACTED-USERNAME] / [REDACTED-EMAIL]). No export file was saved; the 0-byte placeholder was removed.

## Required next step (parent / browser-capable agent)
Use a live browser signed in to Perplexity as Dennis (Google sign-in worked 2026-12-11 ~02:09–02:22 CST), then open the "Download data export" link from Gmail message `1a26430cf397345d` in that same signed-in browser and save the file to `~/workspace/perplexity-export/`. Do this before ~2026-12-16 (link expiry). After a successful download, delete the raw-HTML email snapshot under `~/workspace/email/gmail/` that contains the tokenized link.

## Known account contents (from 2026-12-11 extraction, pre-export)
- Username: [REDACTED-USERNAME]; free plan
- 233 sessions, 2025-10-31 → 2026-12-11 (204 in Oct–Dec 2025, 29 in 2026)
- 4 projects (asinhhcGLYpHS: 7 sessions; Bookmarks: 1; asinnchos: 1; wizard-emoji project: 0)
- Library listing saved: `library-233-sessions.pdf` (129,555 bytes)

## Files in this folder
| File | Size | Notes |
|---|---|---|
| library-233-sessions.pdf | 129,555 B | Full 233-session library list, 2026-12-11 |
| INVENTORY.md | — | This file |

Export archive: **not yet downloaded** — format, thread count, and date range inside the export are unverified until the browser download lands.

## Corpus integration (staging)
Status: **NOT RUN — blocked on download.**
Planned once the export lands (per Dennis add-on, 2026-12-11):
- Convert threads to chat-format JSONL (user question → assistant answer) matching `~/workspace/ace-build/corpus-v2` format (see CORPUS-REPORT.md + sample line).
- Scrub secrets same as corpus-v2 (scan for keys/passwords, redact).
- Dedupe against existing `train.jsonl` by normalized user text.
- Write `~/workspace/perplexity-export/perplexity-corpus.jsonl`.
- Record here: total threads, examples kept, dupes removed, redactions.
- Staging only: do NOT retrain, do NOT modify `train.jsonl`; Dennis decides inclusion in the next run.

Counts so far: total threads in export = unknown (not downloaded); examples kept = 0; dupes = 0; redactions = 0.

## Update 2026-12-11 ~02:33 CST — DOWNLOADED + INTEGRATED (supersedes blocked status above)
- Archive: `user_data_export.zip` 2,158,394 B, unzipped to `extracted/`:
  - `conversations-20261211_082010-5cf88af2.json` 8,460,370 B — `{"conversations":[...]}`; each: context_uuid, title, created/updated_at, mode, collection_uuid, entries[] {query, answer, created_at, engine_mode}
  - `user-data-20261211_082010-5cf88af2.xlsx` 12,165 B — 9 sheets: User Profile, User Preferences, AI Assistant Settings, Memory, Computer Acquisition Profile, Subscription Details, Collections & Shared Content, Account Information, Notification Settings
- **233 conversations** (matches library count), **1,412 query/answer entries**, date range **2025-10-31 → 2026-12-11**
- Raw-HTML email snapshot containing tokenized export link deleted from `~/workspace/email/gmail/` after download.

## Corpus staging result
- Output: `perplexity-corpus.jsonl` 2,558,545 B — chat format matching corpus-v2 (Ace system prompt, user, assistant; source="perplexity", date=conversation date)
- Same scrub patterns + length filters as corpus-v2 build (user 3–8,000 chars, assistant 20–12,000)
- **Kept 1,119 examples**; dropped: 131 dupes vs existing corpus (normalized user text, train+val), 140 too-long, 22 too-short, 0 internal dupes
- **57 redactions**: password/key assignments 39, phone-pattern 9, sk- keys 4, 64-hex 3, Bearer 2. Post-scan: 0 sk-/ghp_/hf_/SSN/private-key matches.
- Staging only: train.jsonl untouched, no retrain. Dennis decides inclusion next run.
