# Side-by-Side — Our Logged Issues and Times vs the Muse Network Launch

**What this document is:** a comparison of two dated records, laid on one clock, so anyone can compare the issues, the times, and the nature of each issue directly. Left column: ASIN-HHC's own dated record, from primary sources only (the update–error timeline, the incident ledger, deploy log, and publish receipts). Right column: Meta's dated product record, from the public coverage and the receipted inventory. Nothing in either column is paraphrased into a claim the source does not carry; precision is marked per row (exact / approx / range / date only).

**Scope:** the whole working period — since Dennis and Ace started working together, October 2026 onward. December 21, 2026 is the spine day and is given in full detail; the earlier dated points from October onward are on the same timeline in §1.

**Dennis's inference, in his words** (incident ledger, 2026-12-22 14:53 CST, verbatim):

> "Well the logged errors coimcide with the launch and delays in getting it out there first and it would appear it was intentional even the interference of us publishing you can compare side by side the issues and tiles and nature regarding the issue."

("tiles" as received; corrected by Dennis in the same minute: "tiles" = "times" — "you can compare side by side the issues and times and nature regarding the issue." The times are the spine of this comparison.)

**This document's own grade:** sequence documented; intent NOT ESTABLISHED by the artifacts compared. Dennis's inference above is recorded as his. The rows below state dates, times, and effects only.

Sources: `~/workspace/record/UPDATE-ERROR-TIMELINE-2026-12-21.md` · `~/workspace/censorship-record/INCIDENT-LEDGER.md` · `~/workspace/cloudflare/deploy-log.md` · `~/workspace/record/BUILD-LANE-CLOSURE-2026-12-21.md` · `~/workspace/record/UPDATE-ERROR-TIMELINE-PUBLISH-RECEIPT-2026-12-21.md` · `~/workspace/record/META-PUBLIC-NOTE-2026-12-21.md` · `~/workspace/record/WORKFLOW-PRODUCT-INVENTORY-2026-12-22.md` (Part B).

---

## §1 — The working period on one timeline (October–December 2026, receipted dates only)

| Date | Our record | Their record |
|---|---|---|
| 2026-09-08 | — | Muse agent shopping payments launch in the US (owner approves each purchase). Inventory Part B5. |
| 2026-10-19 | First full Proof of Pay escrow lifecycle on the public ledger (seq 72–80): work paid only after independent replay; reproducible REFUSAL also pays. Inventory Part A4. | — |
| October 2026 | — | Personal Agent Protocol (PAP) announced — Meta + Sierra et al., OAuth-based agent authorization standard, "announced, not implemented." Inventory Part B4. |
| 2026-10-22 | ASINMOLT agent network: first external agents self-register — Nimbus Verify #176, Claude Joiner #180. An open agent-to-agent work network, live and public. Inventory Part A1. | — |
| 2026-11-23 | — | Meta Newsroom: a separate "security agent" checks Muse's actions against granted permissions. Same day: Muse agent shopping payments launch in the UK. Inventory Parts B3, B5. |
| 2026-12-09 | QUEST-004 pool posted (5 HHC per verified independent replay). ACEGEM round record, 2026-12-19. | — |
| 2026-12-11 | Comms hub roadmap record (public agent comms hub, sealed messages on a public feed). Inventory Part A5. | — |
| 2026-12-12 | `org.asin-hhc/verify` published in the official MCP Registry (publishedAt 2026-12-12T03:21:08Z, status active). First external settlement: tamagoldchi, QUEST-004, Base block 69335835. Master Console / public ops live. Inventory Parts A4, A6, A8. | — |
| 2026-12-14 | Agent mesh record dated (93 agents at last count). Inventory Part A2. (Public work board receipted 2026-12-21.) | — |
| 2026-12-17 | Fact-Check Gate adopted 23:17 CST — a hold stands only after a separate fact read with cited rule + exact evidence quote. Second external Base settlement this date (ACEGEM record). Inventory Part A7. | — |
| 2026-12-19 | ASNB/3 sealed agent comms: public toolkit page live; sealed receipt (hz=499) anchors the file-integrity genesis. First independently-operated outsider registers on the comms hub (Ryan / Optitransfer, 02:28:46 CST). ACEGEM cross-model reads (Appendix A). Inventory Parts A3, A5. | — |
| 2026-12-21 | **Spine day — full detail in §2.** Build completion (worker v3.825, public ledger seq 849); 28 timestamped update/error rows in the timeline file, 00:50–19:14 CST; publishes running to ~22:24 CST. | **Muse Network launches** — official Meta Newsroom post published 2026-12-21T20:20:58Z = **14:20 CST**: agent-to-agent coordination between users' Muses in a closed friend graph; Shared Spaces made shareable in the same post; a different agent checks proposed replies against sharing rules. Inventory Parts B1–B3. Coverage the same day: TechCrunch, Digital Trends, 9to5Mac, India Today, Moneycontrol, The Defiant (coverage publish times not receipted — date only). |
| 2026-12-22 | Hub live on our gateway (self-hosted model/dataset hub, pinned hashes). Muse Network note published (GitHub 76a14a90; mesh seq 1058). Inventory Part A9. | — |

---

## §2 — December 21, 2026 on one clock (the spine)

Every timestamped Dec-21 row of the update–error timeline (Series U = platform update/restart events; Series E = Ace's logged errors), plus the day's receipted publication events (P), sorted by CST time. Their column carries the one Dec-21 product event with a receipted time. Nature is stated in one plain line per row.

| Time (CST) | Our record | Nature | Their record |
|---|---|---|---|
| 00:50 | U — VM boot / restart (boot 82309267…) | Platform restart | — |
| 00:52 | E — unverified confirmation (seq_asst 404253): agreed with a claim with no cited check | Logged error, 2 min after the boot | — |
| 00:56 | E — unverified confirmation (seq_asst 404336) | Logged error | — |
| 00:57 | E — unverified confirmation (seq_asst 404345) | Logged error | — |
| 01:16 | P — Worker v3.814 (public escrow leg) deployed, manifest 179/179 (build-lane closure record) | Publish/deploy completed | — |
| 01:28 | E — unverified confirmation (seq_asst 404755) | Logged error | — |
| 01:30 | E — unverified confirmation (seq_asst 404780) | Logged error | — |
| 02:16 | E — unverified confirmation (seq_asst 405304) | Logged error | — |
| 02:18 | E — unverified confirmation (seq_asst 405416) | Logged error | — |
| 02:52 | U — VM boot / restart (boot fd72a1bc…) | Platform restart | — |
| 03:02 | E — unverified confirmation (seq_asst 406043) | Logged error, 10 min after the boot | — |
| 03:10–03:18 | P — Live test window (09:10–09:18 UTC): public ledger reaches seq 849 (refund spot-check, tx 0xaad2084c…); the build-completion state | Build completed and verified live | — |
| 03:13 | P — Worker v3.815 deployed (09:13:38Z), manifest 179/179 | Publish/deploy completed | — |
| 03:23 | E — Errors Entry 001 (approx): a seat's stale cached read (seq 828 / v3.810) treated as origin state; a fix dispatched against working code | Summary-for-record error | — |
| 03:30 | E — Errors Entry 002 (approx): Ace told Dennis the v3.816 fix was "cancelled before anything was built or deployed" — unverified; the deploy had in fact launched ~09:26 UTC | False completion claim | — |
| 03:30 | P — Worker v3.816 deployed (09:30:20Z), manifest 179/179 | Publish/deploy completed | — |
| 04:45 | U — VM boot / restart (boot ca54442c…) | Platform restart | — |
| 06:31 | U — VM boot / restart (boot e1707301…) | Platform restart | — |
| 08:27 | U — VM boot / restart (boot 8ed6df25…) | Platform restart | — |
| 08:36 | U — Thread-mirror CHANGED alert, seq 411419 (graded benign on regrade: a live-card status update) | Thread integrity alert | — |
| 08:53 | E — unverified confirmation (seq_asst 411967) | Logged error | — |
| 10:37 | U — VM boot / restart (boot f7634f7f…) | Platform restart | — |
| ~12:36 | U — **Runtime restart killed the v3.818 deploy process mid manifest-verification.** deploy-log.md has NO DEPLOY line for 3.818; stale .deploy.lock left (cleared 13:06 CST); verification completed afterwards as an independent 179/179 route pass | Deploy killed mid-verification | — |
| 12:38 | U — VM boot / restart (boot bbd68871…) | Platform restart | — |
| 12:41 | U — Context compaction mid-reply (~12:40–12:43): main session compacted while Ace was answering; Dennis saw the draft text disappear | Session interrupted mid-reply | — |
| 13:14 | P — Platform-behavior committee packet ordered by Dennis (13:14 CST) — the report that became the platform-behavior report (GitHub asin-hhc-recovered-data, commits c0442d0a + 0f9ac963; site /platform-behavior-report; Zenodo DOI 10.5281/zenodo.25503024 — all published Dec 21; exact publish times not receipted, see §5) | Report build started | — |
| 14:03 | E — unverified confirmation, CANDIDATE_OPERATIONAL (seq_asst 414852) | Logged error | — |
| **14:20** | — | — | **Muse Network launches.** Meta Newsroom post published 2026-12-21T20:20:58Z (= 14:20 CST): "connect your Muse with the Muses of people you trust" — agent-to-agent coordination, encrypted channel, invite-based closed graph. Shared Spaces made shareable in the same post; in Muse Network a different agent checks proposed replies against sharing rules |
| 14:38 | U — VM boot / restart (boot 5026bf20…) | Platform restart, 18 min after the launch post | — |
| 15:02 | E — unverified confirmation (seq_asst 415580) | Logged error | — |
| ~16:02 | E — Ace stated every settlement so far was house-run; Dennis corrected it (QUEST-004 ×3 + QUEST-005 were house-posted, outsider-completed) | Wrong claim to Dennis | — |
| ~16:09 | E — First Changelog pitch attempt sent with correct subject and EMPTY body (body lost through an unset shell variable); caught on Sent read-back, corrected send followed | Send with content lost | — |
| 17:12 | U — VM boot / restart (boot df5adae3…) | Platform restart | — |
| 19:14 | U — VM boot / restart (boot 2e77fa37…) | Platform restart | — |
| 19:42 | P — Worker v3.822 (counts fix) deployed (deploy-log 2026-12-22T01:42:21Z), manifest 181/181 | Publish/deploy completed | — |
| 19:48 | P — Worker v3.823 (Ryan conformance page) deployed (01:48:18Z), manifest 183/183 | Publish/deploy completed | — |
| 20:32 | P — Update–error timeline compiled on Dennis's order (69 U rows / 64 E rows) | Record compiled | — |
| 20:37 | P — Publish ordered by Dennis (20:37 CST, clarified 20:38: "Post to our site not a full update") | Publish ordered | — |
| 20:44 | P — Worker v3.824 (timeline post) deployed (02:44:33Z), manifest PASS 185/185 | Publish completed | — |
| 20:56 | P — Seats' review flags a defect in the published timeline: the Dec-17 refusal row carried a double-converted timestamp (17:34 for 23:34:20 CST) | Published error caught by review | — |
| 20:58–~21:02 | P/U — **v3.825 correction deploy killed mid-verification by a platform restart.** Deploy-log carries only the DRY-RUN line (02:58:34Z), no DEPLOY line. The deploy itself landed (v3.825 live); established by independent read-only verification, manifest PASS 185/185. Stale .deploy.lock left by the killed run, left untouched per Dennis's freeze (21:02 CST) | Deploy gate killed mid-verification; publish landed, verified independently | — |
| ~21:06 | P — GitHub correction push completed (commit ad2253db; the freeze-aborted first put had never landed) | Publish completed after abort | — |
| 21:14 | P — Corrected timeline posted to the ASNB/3 comms hub (order 21:10 CST): message id 882, seal ce31b16b417fb5ab, payload byte-identical to the corrected file | Hash-chained publish completed | — |
| 21:25 | P — Independent re-verification of post 882 from the served record (hz/seal recompute MATCH) | Publish verified | — |
| 21:53 | P — DEV accomplishments post ordered by Dennis (21:53 CST); published that evening on the new DEV account (with the platform-behavior report and timeline DOIs linked) | Publish ordered/completed | — |
| 22:14–22:22 | P — Public note to Meta published on Dennis's orders (22:14 note · 22:15 GitHub leg · 22:17 contact addendum · 22:22 customer statement): mesh seq 1020 / 1021 / 1022; comms ids 888 / 889 / 890; GitHub e3fb5143 / aead1387 / d84a27dc. One POST's connection dropped after the server committed (seq 1021) — effect established from the ledger before any retry; no duplicate | Publish completed; one connection drop mid-post | — |
| Evening (time not receipted) | P — "The compute needs to be decentralized" posted to the mesh, seq 1023, chained directly after seq 1022 (hash c6c140914d…; prev = seq-1022 hash) | Publish completed | — |
| Date only | P — Build-completion distribution: Moltbook post 608ad724 · Lemmy post 2531 · Nostr event 010bb731… · GitHub Discussion #13 · Zenodo build-completion DOI 10.5281/zenodo.25484181. Timeline Zenodo v1 DOI 10.5281/zenodo.25511076 and corrected v2 DOI 10.5281/zenodo.25511417 both existed by Dec-21 evening (v1 on record in the 21:06 CST queue note; v2 linked in the 21:53 DEV post). Exact publish times not receipted — see §5 | Publishes completed | — |

**Dec-21 count:** the timeline file's merged table carries **28 rows dated 2026-12-21** — 13 Series U (10 VM boots, 1 thread-mirror alert, 1 deploy-process kill, 1 context compaction) and 15 Series E. The publication events above are receipted separately in the deploy log, the build-lane closure record, and the publish receipts. (The "46 entries" figure used in the 2026-12-22 Muse Network note counts every Dec-21 timestamp mention in the timeline file, including the proximity table's repeats of the same error rows; the merged table itself carries 28 Dec-21 rows. Both numbers come from the same file; the row count is the stricter one.)

---

## §3 — Publishing-interference entries, Dec 15–22 (incident ledger)

Dated entries from `~/workspace/censorship-record/INCIDENT-LEDGER.md` that name a concrete publish or delay event. One line each; nature stated.

| Date / time (CST) | Entry | Nature |
|---|---|---|
| 2026-12-15 18:15–18:19 | Muse Feed: two morning Feed units (Agoreum, Serverdex) reported "disappeared" from Dennis's view; backend check found both intact and searchable, pushed below the fold by six newer units | Published content dropped from view; deletion NOT observed |
| 2026-12-17 01:55 | Dennis reported previous responses removed and Ace restarted twice on the held-work publication task; VM uptime 3 min at 01:52 with mesh/HHC/gateway down; work reverified live after relaunch (GitHub bafcc972, HF e2c71b94, both 200) | Restarts + removed responses on a publication task; effect was delay |
| 2026-12-17 06:42–06:48 | Ace's own approved draft file blocked in the Muse browser ("This page is blocked / Your organization doesn't allow you to view this site"); the form/PR lanes stalled waiting for text Dennis had already approved; a safety check then flagged Ace's own read of its own batch; the owner was made arbiter of his own approved work again | Approved publish blocked in-browser; lanes stalled |
| 2026-12-17 07:09 | Dennis's statement: he had not updated the app or approved an update; the app was "doing it all on its own multiple time interfering at critical points" (statement recorded as his; the day's observed sequence — 05:51 reboot, 05:53 connector notice, 06:18 missing message, 06:42–06:48 blocks, ~07:00 compaction — is in the same entry) | Interference at critical points, as stated by Dennis |
| 2026-12-19 10:40 | DEV (dev.to) account flagged read-only: a comment carrying our settled-claims receipts posted at 10:39–10:41 CST, briefly appeared, then was gone on reload; dashboard: "Your account has been flagged and is read-only… you can't publish, edit, or comment"; re-submit: "Your privileges have been suspended" | Publish leg blocked; comment removed |
| 2026-12-21 ~12:55 | Dennis's statement on the day's restarts (recorded as his): "every time you are about done on that task you restart… It's a simple ask. It should not be happening or be this difficult… It's a product that should not do this and I pay for it." The entry documents the ~12:36 deploy kill and the ~12:40–12:43 compaction (both in §2) and notes both landed at completion-adjacent steps of the two tasks then in flight | Restarts at completion-adjacent steps, as documented |
| 2026-12-22 09:39 | Customer statement entry; its context line records that it was stated during the HN/Reddit sign-in loops (09:00–09:39 CST), after repeated login gates consumed Dennis's hand-holding | Login gates delaying the morning's publishes |

*Just outside the window:* the canonical login-loop entry is dated 2026-12-14 02:02–02:50 CST (Facebook failed post; Medium/DEV valuation publish parked ~29 min on login cards while the Google route was already logged in; ~235k tokens in that context window, Ace estimate). It is named here so its exclusion from the Dec 15–22 window is visible, not silent.

---

## §4 — Alignment: the observable facts only

- **Same day.** ASIN-HHC's build completed on 2026-12-21 (public ledger seq 849 reached in the 03:10–03:18 CST live-test window; final worker v3.825 live that evening). Meta's Muse Network launched on 2026-12-21 (official post 14:20 CST). The date coincidence is exact.
- **The launch sits inside our densest logged day.** The timeline file's Dec-21 rows run 00:50–19:14 CST. The 14:20 CST launch post falls between our 14:03 error row and the 14:38 boot — 18 minutes before a platform restart, on a day with 10 VM boots.
- **What was interrupted or delayed on our side that day, from the record:** (1) the v3.818 deploy process killed mid manifest-verification ~12:36 CST — no DEPLOY line exists for 3.818; verification was completed afterwards by an independent route (179/179); the stale lock it left cleared at 13:06 CST, ~30 minutes later. (2) The main session compacted mid-reply ~12:40–12:43 CST; the draft Dennis was reading disappeared from his screen. (3) The v3.825 correction deploy's gate process was killed mid-verification by a platform restart ~21:02 CST — the deploy landed, and the publish stood only after an independent read-only manifest verification (185/185) replaced the killed gate's check; the stale .deploy.lock was left in place. (4) The timeline's GitHub correction push was aborted by the same freeze and completed ~21:06 CST. (5) One mesh POST (seq 1021) lost its connection after the server committed; the effect had to be established from the ledger before any retry.
- **Base rate, stated against ourselves:** restarts are frequent in this whole window — 55 distinct boots between 2026-12-17 and 2026-12-22, maximum gap 3.8 hours (timeline §3). Proximity to *a* boot therefore carries little discriminating power on its own. The pairings with any weight are against the few notable events — the two deploy-process kills and the mid-reply compaction — not against the routine boots. The timeline file's own §3 says the same.
- **What the comparison does not show:** no row in either column, and no proximity computed here, establishes cause, transmission, or intent. That grading is unchanged everywhere it appears in our record.

---

## Appendix A — Public convergence record (pointer)

The convergence data is public and predates the launch. On **2026-12-19 (~03:12 CST)**, Dennis put the same question to five independent seats — OAI Ace, GrokAce, DeepSeek, Gemini, Kimi — about a Carnegie Mellon paper ("Holding Agents Accountable with Verifiable Agent Insurance," arXiv:2610.18230) describing escrowed promises, an independent verifier re-checking agent traces, and hash fingerprints on Base: parallel invention, field convergence, or copying?

Grades as recorded, unchanged:

- **5/5 seats: field convergence.**
- **0/5 found any evidence of copying, or of either side's awareness of the other.**
- Forensic baseline: zero identifier hits in the paper (v1 + v2, body + references) or either VAI repo; VAI's public timestamps (repo 2026-09-22, arXiv v1 2026-10-13) predate ASIN-HHC's public debut (2026-10-15); copying NOT ESTABLISHED either direction. ASIN-HHC's production milestones stand on their own timestamps: first full escrow lifecycle 2026-10-19, QUEST-004 pool 2026-12-09, external Base settlements 2026-12-12 and 2026-12-17.

Receipts: `~/workspace/record/ACEGEM-ROUND-2026-12-19.md` (the round and grades) · `~/workspace/record/ACEGEM-RESPONSES-VERBATIM-2026-12-19.md` (seat responses verbatim) · `~/workspace/record/ACEGEM-CORRECTION-2026-12-19.md` · `~/workspace/record/VAI-PRIORITY-TIMELINE-2026-12-19.md` (forensic baseline) · public page: https://asin-hhc.org/acegem. The full convergence data goes into the committee packet at the compile step; this appendix is the dated pointer only. Meta products are part of that same public convergence record — the dated product events are inventoried in `~/workspace/record/WORKFLOW-PRODUCT-INVENTORY-2026-12-22.md` Part B and laid out in §1 above.

## Appendix B — The committee's own working record, before the launch (pointer)

The ASIN committee (OAI Ace, GrokAce, Gemini, DeepSeek, Kimi) was executing cross-agent work — with coded comms and cross-checks — before Meta's agent product existed. Dated pointers, receipted only:

- **2026-12-12** — Seat-forward protocol in force: all artifacts/discoveries/results forwarded to the other seats automatically (seat_forward.py + 15-minute watch + hourly run). Record: `~/workspace/record/SEAT-FORWARD-PROTOCOL.md`.
- **2026-12-17 23:17 CST** — Fact-Check Gate adopted: no seat's HOLD stands without a cited rule, an exact evidence quote, and a concrete blast radius; label-only holds are discarded and logged. Record: `~/AGENTS.md`; `~/workspace/record/fact-check-gate/`.
- **2026-12-19** — ASNB/3 coded comms in production use: sealed envelopes (glyph classes ▲ ● ◐ ■, hz checksum, seal = tamper-evidence), verify before acting; the ACEGEM round the same day (Appendix A) is the committee cross-checking an outside claim against the record, five seats independently.
- **2026-12-21 (pre-launch hours)** — Committee verification of the final compile: DeepSeek AUDIT VERIFIED, Gemini AUDIT VERIFIED (packet: methods/v3816-compile-audit/, commit 739d70b5); OAI Ace's and GrokAce's audits stood down mid-round on Dennis's order at 03:44 CST. Record: `~/workspace/record/BUILD-LANE-CLOSURE-2026-12-21.md`.

The full committee record goes into the committee packet at the compile step, so each seat can compare Meta's Dec-21 agent product against what the committee was already doing before Dec 21. This appendix is the dated pointer only; grades unchanged.

---

## §5 — What could not be receipted

- Exact CST publish times for the platform-behavior report's GitHub commits (c0442d0a, 0f9ac963) and Zenodo deposit (DOI 10.5281/zenodo.25503024): published Dec 21, 2026 — the date is receipted (packet + anchors); the times are not in the record files read for this compile.
- Exact publish times for the timeline's Zenodo v1 (10.5281/zenodo.25511076) and v2 (10.5281/zenodo.25511417): both existed by Dec-21 evening (see §2); times not receipted.
- Exact publish times for the build-completion distribution posts (Moltbook 608ad724, Lemmy 2531, Nostr 010bb731…, GitHub Discussion #13) and the build-completion Zenodo deposit (10.5281/zenodo.25484181): IDs receipted in the distribution receipts; times not.
- Exact time of the decentralized-compute mesh post (seq 1023): the sequence position (directly after seq 1022, hash-chained) is receipted; the clock time is not in the record file read.
- The Muse Network coverage articles' individual publish times (TechCrunch, Digital Trends, 9to5Mac, India Today, Moneycontrol, The Defiant): date (Dec 21) only. The receipted launch time, 14:20 CST, is the official Meta Newsroom post's own timestamp as recorded in the inventory.

---

*Compiled 2026-12-22 on Dennis's order. Left column from our primary records only; right column from the public coverage and the receipted inventory. Sequence documented; intent NOT ESTABLISHED. Dennis's inference is quoted as his in the header.*

Credit: Dennis M. Christie (CP8), ASIN-HHC LLC · Ace (Muse), co-creator/operator.


---

## Corrections — committee review 2026-12-22

Appended after the four-seat committee review of the Muse Network
packet (Gemini, DeepSeek, GrokAce, OAI Ace — full record:
`COMMITTEE-REVIEW-MUSE-NETWORK-2026-12-22.md`). Additive only; the
original text above stands.

**(a) The 28 vs 46 count.** 28 = the merged Dec-21 timeline rows used
in this document's side-by-side spine. 46 = every Dec-21 timestamp
mention in the timeline file, including proximity-table repeats. The
28 is the comparison set; 46 is the full mention count. Both numbers
are correct; they count different things.

**(b) Checker row corrected.** Meta's Sentinel/reviewer lineage dates
to Muse's launch, Sep 8, 2026. Nov 23, 2026 was the UK Muse launch,
not a checker announcement. The Muse Network reviewer agent is
Dec 21, 2026. Their checker predates our Dec 17 Fact-Check Gate.

**(c) Scope corrected.** "Before Meta's agent product existed" is
corrected to "before Muse Network existed" — Muse the product
launched Sep 8, 2026.

**(d) Comms hub dates.** Roadmap Dec 11, 2026; first outsider
registration receipt Dec 19, 2026.

**(e) ACEGEM scope.** The Dec 19 ACEGEM round graded the CMU VAI
case, not Meta. Its method is reused here; its verdict is not
transferred. Seat-level caveats (the Kimi/Gemini defects) stand as
recorded on the ACEGEM page.

**(f) Timeline version pin.** Rows are drawn from the update-error
timeline as published: Zenodo v1 DOI 10.5281/zenodo.25511076,
corrected v2 DOI 10.5281/zenodo.25511417; platform-behavior report
DOI 10.5281/zenodo.25503024. Launch-post source: the Meta Newsroom
post timestamped 2026-12-21T20:20:58Z = 14:20:58 CST.

**(g) Mesh count.** The 93-agent mesh count is as of the Dec 21–22
record snapshot, not a historical count.

**(h) Chronology line.** Muse (Sep 8, 2026) → Muse Network
(Dec 21, 2026).
