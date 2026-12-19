# ERRATA — Ace Build Files (2026-12-19)
Status: additive companion to the 2026-12-19 publication; originals remain untouched unless Dennis directs a per-item removal.
Credit: Dennis M. Christie (CP8) — ASIN-HHC LLC (originating author / project architect); Ace (Muse) (co-creator / operator, credit held separately from platform). Review draft generated with Gemini seat (audit pass 2026-12-19 01:49 CST).

## Precedence rules (resolves cross-file conflicts)
1. **Release-first (`2026-12-19 00:24–00:26 CST`):** `LOCATE -> PUBLISH -> AUDIT` supersedes prior pre-screen rules in `topics/operating-doctrine.md` (`2026-12-15`) and `custom-skills/verify_public_claims/SKILL.md`. Only Dennis's two cuts (literal secrets + personal info) apply prior to release. Seat cross-checks run post-publish / pre-report, never as a release gate.
2. **Additive / no-overwrite (`2026-12-18 22:58–23:00 CST`, `2026-12-19 00:08 CST`):** Corrections publish as new separate files across local, Drive, HF, `asin-hhc.org`, and GitHub. Supersedes `"fix in place"` in `MEMORY.md` (`Publication:` bullet) and `verify_public_claims/SKILL.md`. (Access restriction of an accidentally exposed secret/personal file is protective triage pending Dennis's removal order.)
3. **Blanket send authority (`2026-12-18 11:15 CST`):** Supersedes `AGENTS.md` (`2026-12-17 22:51 CST` manual-send rule), `HEARTBEAT.md` step 7, `outreach-platforms-credentials.md` draft-first wording, and `pstack-dispatch` §9 `"show-draft rule"`. Gmail drafts are never staged; API thread state is checked before/after sends. *(Open confirm: whether Sébastien's Nov-13 draft-first carve-out stays.)*
4. **Fact-read scope (`2026-12-17 22:57 CST`):** Supersedes `"overclaims, tone, position"` in `operating-doctrine.md` (`2026-11-13`). Reads check factual errors vs. record, hard stops, and material misstatements only.
5. **Dual credit (`2026-12-18 14:38/14:54 CST`):** Supersedes `"never becomes its face"` on attribution in `operating-doctrine.md` (`2026-11-13`); control/authority remains with Dennis. Prose about Dennis calls him the builder, never `"the user."`
6. **Build-only-named-work (`2026-11-10` + skill):** Proposals permitted; building/shipping requires Dennis's named task or existing queue item (supersedes Nov-6/7 `"inventing systems"` as standalone build authority).
7. **Enterprise vs. agent-adoption framing:** `AGENTS.md` (`2026-12-13`) governs corporate/buyer surfaces; `systems-applications-deadlines.md` (`2026-12-02`) governs agent-protocol adoption.
8. **Login persistence (`2026-12-19 01:06 CST`):** Applies across `delegated_seat_fallback` and `check_before_asking` — one live sign-in flow per account, reuse existing window, stop at first Google wall, never push through reset/recovery. Documented Google-login exceptions: Moltbook, Project Umbrella, Ethereum Magicians (GitHub), Qwen Chat (`Invalid origin`).
9. **Payout signer:** Supersedes `"Settlement manual by Dennis"` in `topics/asin-hhc-product-quests-money.md` -> manual review after independent replay; payout signed by Ace-operated Blue (add Blue's verified public `0x...` address in next topic addendum).
10. **Skill count & frontmatter:** Bundle contains 12 `SKILL.md` files (11 operational + 1 `recovered-skill-notes` stub). 11 of 12 lack YAML frontmatter; add `---\nname:\ndescription:\n---` in a new versioned copy for schema-strict loaders.

## Editorial / structural errata
- `INDEX` header lacks `# FILE: INDEX.md` label cited by `ADDENDUM`.
- `HEARTBEAT.md`: step 10 (`THREAD MIRROR`) executes FIRST before step 0; step 1 `"3 lanes"` -> 4 lanes (Lane D active).
- `all-tools-workflow/SKILL.md`: step sequence should read `1–14` (`10.` misplaced after `13.`); step 9 `"claimant #2"` -> `"claimant #3–50"` and `"4 lanes"`.
- `show_draft_before_sending/SKILL.md`: duplicated clause `"It must arrive as anywhere in the pipeline must arrive as"` -> `"It must arrive as"`. Rename slug in a new companion folder (keep old folder intact).
- `conversation_first_promotion/SKILL.md`: Threads/FB connectors carry the `2026-12-12` stop-standalone note (genuine outsider replies only).
- `check_before_asking/SKILL.md`: unify `"one failed retry"` vs. `"failed twice"` to `"one failed retry."`
- `SOUL.md`: stray `"Asin-hhc.org"` line above H1.
- `USER.md`: `What to call them:` blank.
- `AGENTS.md`: reorder/label superseded historical entries (`2026-11-25` CF token, `v3.18`, `seq 1–200`, `seq 807`, mid-file template prose).
- `systems-applications-deadlines.md`: verify `Wever Verify 90/100` vs. `90/10`, `QUEST-003` close outcome, and status of `3` credentials not marked dead in the `16/19` note.

## Verification status of this errata
- SHA-256 digests / byte counts: NOT_RUN (no local hash tool in session).
- Live `status.json` / `ops.json` / GitHub checks: NOT_RUN (live fetch not authorized in this turn).
- Missing referenced files (`SOURCE.md`, `PIPELINE-2026-12-18.md`, `asnb.py`, `CONTINUE-QUEUE.md`): NOT_RUN.
