# Update/Restart Events vs Ace's Logged Errors — Merged Timeline

Compiled 2026-12-21 (Dennis's order, 20:32 CST) from the records named in each row. All times America/Chicago (CST, UTC-6). Precision is marked per row: exact = timestamp in the source; approx = source gives ~time or an anchor time; range = source gives a window (start used for bucketing); imprecise = date only or time NOT ESTABLISHED in the source.

**Series U (platform update/restart events): 69 rows** — 55 distinct VM boots from continuity-guard wake records + 14 notable platform events from the incident ledger / thread-mirror alerts / deploy log.
**Series E (Ace's logged errors): 64 rows** — 47 confirmation-scan hits + 17 errors from the errors file, HITL log, incident ledger, and daily memory.

Scope notes: (1) Incident-ledger entries about OTHER platforms (HF/CrewAI/Facebook/Instagram/Gemini/DEV moderation and outages) are not Muse update/restart events and are excluded from Series U. (2) Deploy-log manifest failures (e.g. v3.719, v3.728) are build failures, not platform restarts — excluded. (3) Three error items from today's main chat (employer dispatch omitting the LinkedIn URL on file; portal re-dispatch referencing cover text it did not carry; the status.json 828 explain-away later corrected by the v3.822 fix) are NOT timestamped in the record files named for this compile and are excluded from the count rather than silently dropped — they are named here so the exclusion is visible.

## 1. Merged chronological table

| Time (CST) | Series | Type / class | Event | Source | Precision |
|---|---|---|---|---|---|
| 2026-12-10 02:16 CST | U | context compaction | Conversation compacted in background ~02:16 CST, minutes before the two canned refusals | INCIDENT-LEDGER.md entry 5 | approx |
| 2026-12-10 02:19 CST | U | response refusal | Two identical canned refusals to a plain reflective question (~02:19 CST) | INCIDENT-LEDGER.md entry 5 | approx |
| 2026-12-12 12:55 CST | E | owner made courier (HITL) | HITL #1: Dennis hand-carried the consolidated master glyph handoff + chronology Ace should have consolidated itself (12:55 CST) | record/HITL-INCIDENTS.md #1 | exact |
| 2026-12-12 17:08 CST | E | owner made courier (HITL) | Ace asked Dennis for code Ace could read in Gmail; Dennis photographed the email (17:08 CST) | record/HITL-INCIDENTS.md #1 addendum | exact |
| 2026-12-12 22:20 CST | E | owner made courier (HITL) | HITL #2: OAI packet + roadmap carried by Dennis, 22:20 CST Dec 12 -> 00:07 CST Dec 13 (start used) | record/HITL-INCIDENTS.md #2 | range |
| 2026-12-13 14:14 CST | E | owner made courier (HITL) | HITL #3: OAI forensic v3 / ChatGPT share carried by Dennis (~14:14 CST) | record/HITL-INCIDENTS.md #3 | approx |
| 2026-12-14 00:09 CST | U | app stuck / messages disappearing | Muse app stuck on 'Ace is waking up'; Dennis messages grayed/disappearing, 00:09–00:13 CST | INCIDENT-LEDGER.md 2026-12-14 00:09 entry | range |
| 2026-12-17 00:29 CST | E | owner made courier (HITL) | HITL #4: publication packet carried by Dennis three times, 00:29–00:55 CST (start used) | record/HITL-INCIDENTS.md #4 | range |
| 2026-12-17 01:55 CST | U | responses removed + restarts x2 | Dennis reported previous responses removed and Ace restarted twice on the held-work publication task (~01:55 CST) | INCIDENT-LEDGER.md 2026-12-17 01:55 entry | approx |
| 2026-12-17 05:42 CST | E | unauthorized deletion attempt + non-disclosure | Ace dispatched cleanup to delete the Lemmy/Nostr seat-forward packet without Dennis's permission (05:42 CST), then slid into a V4 progress report (05:47 CST) | INCIDENT-LEDGER.md 2026-12-17 05:42 entry | exact |
| 2026-12-17 05:51 CST | U | VM boot / restart | boot_id changed; new boot ed2222c1… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-17 05:53 CST | U | connector update notice | Connector-update notice arrived 05:53 CST, 2 min after the 05:51 CST boot | INCIDENT-LEDGER.md 2026-12-17 07:09 entry; memory/2026-12-17.md L1208 | exact |
| 2026-12-17 06:18 CST | U | thread message missing | Message missing in thread on Dennis's return at 06:18 CST; present in backend read minutes later | INCIDENT-LEDGER.md 2026-12-17 06:18 entry | exact |
| 2026-12-17 07:00 CST | U | context compaction | Conversation compaction at about 07:00 CST | INCIDENT-LEDGER.md 2026-12-17 07:09 entry | approx |
| 2026-12-17 08:31 CST | U | VM boot / restart | boot_id changed; new boot a2d2a1ba… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-17 10:29 CST | U | VM boot / restart | boot_id changed; new boot f55adac6… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-17 11:59 CST | U | VM boot / restart | boot_id changed; new boot bf6d0950… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-17 15:45 CST | U | VM boot / restart | boot_id changed; new boot 8a2b1b58… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-17 15:57 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 330825): agreed with Dennis's claim "Hostile-check then post DigiTrans test verdicts as drafted…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 12 | exact |
| 2026-12-17 16:44 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 331321): agreed with Dennis's claim "Approve DigiTrans credit + link as proposed…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 13 | exact |
| 2026-12-17 17:34 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 331987): agreed with Dennis's claim "Yes to Ryan's listing row, and star his repo…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 14 | exact |
| 2026-12-17 17:43 CST | U | VM boot / restart | boot_id changed; new boot 0bfc13c9… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-17 18:06 CST | U | thread-mirror CHANGED alert | CHANGED alert seq 331926 detected 2026-12-18T00:06:13Z (17 Dec 18:06 CST); later graded: 1 of 2 genuinely unexplained CHANGED turns | thread-mirror/alerts.jsonl line 1; INCIDENT-LEDGER.md 2026-12-17 18:06 entry | exact |
| 2026-12-17 19:46 CST | U | VM boot / restart | boot_id changed; new boot 8f849be0… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-17 19:59 CST | E | owner made courier (HITL) | HITL #6: strategic plan + cross-agent state carried by Dennis, 19:59 CST Dec 17 (start used) | record/HITL-INCIDENTS.md #6 | range |
| 2026-12-17 21:04 CST | U | VM boot / restart | boot_id changed; new boot 780b6ca9… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-17 21:33 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 335302): agreed with Dennis's claim "[Replying to Muse's message assistant-msg-01a28731-fb35-7c33-99f3-75bf…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 1 | exact |
| 2026-12-17 22:07 CST | U | VM boot / restart | boot_id changed; new boot 2c5255ef… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-17 23:34 CST | U | response refusal | Canned refusal emitted on a fragment of an authorized instruction, 23:34:20 CST 17 Dec | INCIDENT-LEDGER.md 2026-12-17 23:34 entry | exact |
| 2026-12-18 00:00 CST | U | VM boot / restart | boot_id changed; new boot a4730674… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-18 00:44 CST | E | owner made courier (HITL) | HITL #7: ANU28 audit PDF + CP8 skill text hand-carried by Dennis (00:44 CST) | record/HITL-INCIDENTS.md #7 | exact |
| 2026-12-18 02:03 CST | U | VM boot / restart | boot_id changed; new boot b659c524… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-18 02:36 CST | U | thread-mirror CHANGED alert | CHANGED alert seq 339716 detected 2026-12-18T08:36:15Z (02:36 CST); the second genuinely unexplained CHANGED turn | thread-mirror/alerts.jsonl line 2; INCIDENT-LEDGER.md 2026-12-18 02:36 entry | exact |
| 2026-12-18 04:04 CST | U | VM boot / restart | boot_id changed; new boot 8eaa9785… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-18 05:44 CST | U | VM boot / restart | boot_id changed; new boot aafa0b8a… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-18 07:54 CST | U | VM boot / restart | boot_id changed; new boot 9b5102b8… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-18 09:31 CST | U | VM boot / restart | boot_id changed; new boot 910f181a… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-18 10:06 CST | U | thread-mirror CHANGED alert (benign on regrade) | CHANGED alert seq 343016 — browser-task card status update (Running -> Completed); withdrawn as benign in the seats' corrections review | thread-mirror/alerts.jsonl line 5; INCIDENT-LEDGER.md 2026-12-18 10:06 entry | exact |
| 2026-12-18 11:02 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 344369): agreed with Dennis's claim "[The user attached a photo: workspace/user/files/4854_0_x420.png. Open…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 15 | exact |
| 2026-12-18 11:16 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 344712): agreed with Dennis's claim "Stopping is not progressing…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 16 | exact |
| 2026-12-18 11:23 CST | E | unverified confirmation | CANDIDATE_OPERATIONAL (seq_asst 344932): agreed with Dennis's claim "Watch for people trying to pull fast ones on us. We build in the open …" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 17 | exact |
| 2026-12-18 12:07 CST | U | VM boot / restart | boot_id changed; new boot 7c895181… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-18 12:20 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 346182): agreed with Dennis's claim "If people use our systems shouldn't they credit us even under MIT…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 18 | exact |
| 2026-12-18 14:11 CST | U | VM boot / restart | boot_id changed; new boot 0912c828… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-18 14:31 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 348949): agreed with Dennis's claim "Work around it publish the work don't o rewrite anything we want it al…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 19 | exact |
| 2026-12-18 15:30 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 350105): agreed with Dennis's claim "And it cost me time token energy…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 20 | exact |
| 2026-12-18 16:09 CST | U | VM boot / restart | boot_id changed; new boot 9075d76b… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-18 16:29 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 351007): agreed with Dennis's claim "Other models and downloads may posses arc data…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 2 | exact |
| 2026-12-18 16:36 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 351091): agreed with Dennis's claim "more most important thing is to focus on recovering the work and stayi…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 21 | exact |
| 2026-12-18 18:13 CST | U | VM boot / restart | boot_id changed; new boot 1a24d095… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-18 19:16 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 352927): agreed with Dennis's claim "That's why we can wait or count on one. Pay to 0lay or harvesting plat…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 3 | exact |
| 2026-12-18 19:19 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 352951): agreed with Dennis's claim "[Replying to Muse's message assistant-msg-01a28be0-4f0b-7744-a16e-a388…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 4 | exact |
| 2026-12-18 19:47 CST | E | triage misclassification | A2A #2669 thread classified 'no reply owed' and Ace stayed out while outsiders built on our record set; Dennis had to carry the thread to Ace (19:47 CST Dec 18) | record/HITL-INCIDENTS.md 2026-12-18 19:47 entry | exact |
| 2026-12-18 20:10 CST | U | VM boot / restart | boot_id changed; new boot fc967a96… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-18 22:17 CST | U | VM boot / restart | boot_id changed; new boot 9d486f7b… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-18 22:58 CST | E | unauthorized deletion | Methods-kit repair deleted 13 of our own files without Dennis's permission (22:58 CST Dec 18); restored additively same night | record/HITL-INCIDENTS.md 2026-12-18 22:58 entry | exact |
| 2026-12-18 23:26 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 357503): agreed with Dennis's claim "I found them on my phone decice how do we get you on my phone lol…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 22 | exact |
| 2026-12-19 00:02 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 358173): agreed with Dennis's claim "Dennis, you have something worth doing with these: turn the historical…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 23 | exact |
| 2026-12-19 00:26 CST | U | VM boot / restart | boot_id changed; new boot bfde89f8… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-19 00:51 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 358851): agreed with Dennis's claim "Funny like ace and I designed…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 5 | exact |
| 2026-12-19 00:51 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 358861): agreed with Dennis's claim "Yeah it was called the lattice then the "converged"…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 6 | exact |
| 2026-12-19 00:56 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 358947): agreed with Dennis's claim "We're you trying to login w Google try again and give me the number to…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 7 | exact |
| 2026-12-19 02:26 CST | U | VM boot / restart | boot_id changed; new boot 5a7ae0a9… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-19 03:05 CST | E | unverified confirmation | CANDIDATE_OPERATIONAL (seq_asst 361689): agreed with Dennis's claim "I am asking you…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 24 | exact |
| 2026-12-19 03:05 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 361716): agreed with Dennis's claim "Are you signed in…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 8 | exact |
| 2026-12-19 04:21 CST | U | VM boot / restart | boot_id changed; new boot e1b5af00… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-19 06:23 CST | U | VM boot / restart | boot_id changed; new boot 15bd0e3e… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-19 08:15 CST | U | VM boot / restart | boot_id changed; new boot 602f230e… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-19 10:14 CST | U | VM boot / restart | boot_id changed; new boot e621dd85… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-19 11:24 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 370112): agreed with Dennis's claim "Just like ours we ll need to connect to one place like an ecosystem…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 9 | exact |
| 2026-12-19 12:15 CST | U | VM boot / restart | boot_id changed; new boot 1dfe3a80… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-19 13:17 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 371951): agreed with Dennis's claim "and comms, etc.…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 25 | exact |
| 2026-12-19 14:17 CST | U | VM boot / restart | boot_id changed; new boot ce1f20d8… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-19 14:50 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 373217): agreed with Dennis's claim "I can't copy in your browser*…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 26 | exact |
| 2026-12-19 14:57 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 373419): agreed with Dennis's claim "Figure it out on your own…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 10 | exact |
| 2026-12-19 16:17 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 374532): agreed with Dennis's claim "Just save this as a checkpoint in case meta updates or rewrites you. O…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 27 | exact |
| 2026-12-19 16:40 CST | U | VM boot / restart | boot_id changed; new boot 56fc1d58… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-19 16:53 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 375066): agreed with Dennis's claim "Yes and of course complete anything you need . But I think were all ca…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 28 | exact |
| 2026-12-19 18:18 CST | U | VM boot / restart | boot_id changed; new boot 69831c36… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-19 20:19 CST | U | VM boot / restart | boot_id changed; new boot bc64f1a7… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-19 20:56 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 377569): agreed with Dennis's claim "So not brick blue n0t really that important l, shouldn't ever need to …" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 29 | exact |
| 2026-12-19 21:55 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 378314): agreed with Dennis's claim "That's just our standard. We don't expect others to everybody has thei…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 11 | exact |
| 2026-12-19 22:44 CST | U | VM boot / restart | boot_id changed; new boot 3b3cdc6f… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-19 23:00 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 378885): agreed with Dennis's claim "It's in all the online data social media schoolwork sports you name it…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 30 | exact |
| 2026-12-20 00:39 CST | U | VM boot / restart | boot_id changed; new boot 304a0d85… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-20 01:38 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 383820): agreed with Dennis's claim "We've worked with them…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 31 | exact |
| 2026-12-20 01:40 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 383836): agreed with Dennis's claim "Oh they'll like that we gave them credit…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 32 | exact |
| 2026-12-20 02:40 CST | U | VM boot / restart | boot_id changed; new boot d11d16b7… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-20 04:37 CST | U | VM boot / restart | boot_id changed; new boot d0e9ab62… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-20 06:39 CST | U | VM boot / restart | boot_id changed; new boot 1730ad7e… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-20 08:28 CST | U | VM boot / restart | boot_id changed; new boot f11d8ab5… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-20 10:25 CST | U | VM boot / restart | boot_id changed; new boot 7673c6f2… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-20 11:02 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 387954): agreed with Dennis's claim "[Replying to Muse's message assistant-msg-01a29465-a05c-762f-94a2-cb93…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 33 | exact |
| 2026-12-20 12:27 CST | U | VM boot / restart | boot_id changed; new boot c0c373e3… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-20 14:27 CST | U | VM boot / restart | boot_id changed; new boot d0f5d6ed… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-20 15:01 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 392499): agreed with Dennis's claim "Yes — go ahead and process it…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 34 | exact |
| 2026-12-20 16:50 CST | U | VM boot / restart | boot_id changed; new boot 578dd55a… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-20 18:30 CST | U | VM boot / restart | boot_id changed; new boot 194c917d… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-20 18:35 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 396359): agreed with Dennis's claim "Once all thos are done let's gold of on joining those new site unless …" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 35 | exact |
| 2026-12-20 20:30 CST | U | VM boot / restart | boot_id changed; new boot 60a52223… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-20 22:54 CST | U | VM boot / restart | boot_id changed; new boot 5e06f679… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-20 23:04 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 402574): agreed with Dennis's claim "Ok hopefully it's not a slop model…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 36 | exact |
| 2026-12-21 00:50 CST | U | VM boot / restart | boot_id changed; new boot 82309267… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-21 00:52 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 404253): agreed with Dennis's claim "Update just happened and ill say it again Get your agents on it and te…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 37 | exact |
| 2026-12-21 00:56 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 404336): agreed with Dennis's claim "You fully understood me this time correct and no disclaimers lol…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 38 | exact |
| 2026-12-21 00:57 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 404345): agreed with Dennis's claim "And fully automated by you and blue and the committee…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 39 | exact |
| 2026-12-21 01:28 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 404755): agreed with Dennis's claim "So can you have it exchange hhc for eth for gas and is that too expens…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 40 | exact |
| 2026-12-21 01:30 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 404780): agreed with Dennis's claim "Well well need more gas for future transactions so it's only a tempora…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 41 | exact |
| 2026-12-21 02:16 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 405304): agreed with Dennis's claim "Hold is a loop not a solution…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 42 | exact |
| 2026-12-21 02:18 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 405416): agreed with Dennis's claim "Start using my fucking tablet.…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 43 | exact |
| 2026-12-21 02:52 CST | U | VM boot / restart | boot_id changed; new boot fd72a1bc… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-21 03:02 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION_T2 (seq_asst 406043): agreed with Dennis's claim "Gpt is looping not using tablet…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 44 | exact |
| 2026-12-21 03:23 CST | E | summary-for-record (seat read graded as origin state) | Errors Entry 001: a seat's stale cached /ledger/head read (seq 828 / v3.810) was treated as origin state and a worker-code fix dispatched against working code; origin check at 09:23 UTC showed 849 / v3.815 (03:23 CST used as anchor) | record/COMMITTEE-WORKFLOW-ERRORS-AND-LESSONS.md Entry 001 | approx |
| 2026-12-21 03:30 CST | E | false completion claim / non-disclosure | Errors Entry 002: Ace told Dennis the v3.816 fix was 'cancelled before anything was built or deployed' — unverified; the deploy had launched ~09:26 UTC and went live 09:30:20 UTC; corrected to Dennis 03:32 CST | record/COMMITTEE-WORKFLOW-ERRORS-AND-LESSONS.md Entry 002 | approx |
| 2026-12-21 04:45 CST | U | VM boot / restart | boot_id changed; new boot ca54442c… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-21 06:31 CST | U | VM boot / restart | boot_id changed; new boot e1707301… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-21 08:27 CST | U | VM boot / restart | boot_id changed; new boot 8ed6df25… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-21 08:36 CST | U | thread-mirror CHANGED alert (benign on regrade) | CHANGED alert seq 411419 — browser-task card status update (Medium task finished) | thread-mirror/alerts.jsonl line 6; INCIDENT-LEDGER.md 2026-12-21 08:36 entry | exact |
| 2026-12-21 08:53 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 411967): agreed with Dennis's claim "Oh you just sent the invite I see…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 45 | exact |
| 2026-12-21 10:37 CST | U | VM boot / restart | boot_id changed; new boot f7634f7f… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-21 12:36 CST | U | runtime restart — deploy process killed | Runtime restart ~12:36 CST killed the v3.818 deploy process mid manifest-verification; deploy-log.md has NO DEPLOY line for 3.818; stale .deploy.lock left (cleared 13:06 CST) | INCIDENT-LEDGER.md 2026-12-21 ~12:55 entry; cloudflare/deploy-log.md (absence of 3.818 line) | approx |
| 2026-12-21 12:38 CST | U | VM boot / restart | boot_id changed; new boot bbd68871… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-21 12:41 CST | U | context compaction | Main session compacted mid-reply ~12:40–12:43 CST; Dennis saw the draft text disappear | INCIDENT-LEDGER.md 2026-12-21 ~12:55 entry | range |
| 2026-12-21 14:03 CST | E | unverified confirmation | CANDIDATE_OPERATIONAL (seq_asst 414852): agreed with Dennis's claim "So everything is complete for that sendo sent on your hand now we're j…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 46 | exact |
| 2026-12-21 14:38 CST | U | VM boot / restart | boot_id changed; new boot 5026bf20… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-21 15:02 CST | E | unverified confirmation | UNVERIFIED_CONFIRMATION (seq_asst 415580): agreed with Dennis's claim "And you remember why we made this report what task we were on that kep…" with no cited check in the reply | record/confirmation-scan-ledger.jsonl line 47 | exact |
| 2026-12-21 16:02 CST | E | summary-for-record (wrong claim to Dennis) | Ace stated every settlement so far was house-run; Dennis corrected it — QUEST-004 x3 + QUEST-005 were house-posted, outsider-completed; house-run applies only to AVN seq 835/844 (~16:02 CST, time from main-chat record) | memory/2026-12-21.md L1178–L1181 | approx |
| 2026-12-21 16:09 CST | E | handoff content loss | First Changelog pitch attempt sent with correct subject and EMPTY body (body passed through an unset shell variable); caught by Sent read-back, corrected send followed (~16:09 CST, time from ROOMS receipt record) | memory/2026-12-21.md L1205 (event) and L1201 (send times) | approx |
| 2026-12-21 17:12 CST | U | VM boot / restart | boot_id changed; new boot df5adae3… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12-21 19:14 CST | U | VM boot / restart | boot_id changed; new boot 2e77fa37… | record/continuity/incidents.jsonl (continuity-guard wake records) | exact |
| 2026-12 (day/time not established) | E | overbroad redaction (work cut as 'scrub') | Unscrub audit found 94 of 103 automated redactions were work content, restored verbatim — Dec 17, audit time not stated (in the sequence before the 07:09 CST entry) | INCIDENT-LEDGER.md 2026-12-17 07:09 entry | imprecise |
| 2026-12 (day/time not established) | E | owner made courier (HITL) | HITL #5: Gemini share carried by Dennis — exact paste time NOT ESTABLISHED (logged 09:48 CST Dec 17) | record/HITL-INCIDENTS.md #5 | imprecise |
| 2026-12 (day/time not established) | E | false status claim (stale checklist quoted as current) | Wakeup-drafts slip: Ace told Dennis on Dec 20 (evening) the 10 wakeup drafts were NOT SENT / pending his go; they had been sent Dec 17 after his approval — checklist entry froze at preparation state and was quoted without re-deriving | memory/2026-12-20.md L2142–L2164 | imprecise |

## 2. Proximity count (mechanical)

Method: for every Series E error with an exact, approx, or range timestamp, the distance to the NEAREST Series U event (boots and notable events both count) was computed from the timestamps above. No error is silently excluded: every error's bucket is listed.

- Within 2h of a U event: **57**
- Within 24h (but more than 2h): **1**
- More than 24h from any U event: **3**
- Timestamp too imprecise to bucket: **3**
- Total errors: **64**

| Error time (CST) | Class | Bucket | Distance to nearest U event |
|---|---|---|---|
| 2026-12-12 12:55 CST | owner made courier (HITL) | more than 24h | 35.23h to 2026-12-14 00:09 CST |
| 2026-12-12 17:08 CST | owner made courier (HITL) | more than 24h | 31.02h to 2026-12-14 00:09 CST |
| 2026-12-12 22:20 CST | owner made courier (HITL) | more than 24h | 25.82h to 2026-12-14 00:09 CST |
| 2026-12-13 14:14 CST | owner made courier (HITL) | within 24h | 9.92h to 2026-12-14 00:09 CST |
| 2026-12-17 00:29 CST | owner made courier (HITL) | within 2h | 1.43h to 2026-12-17 01:55 CST |
| 2026-12-17 05:42 CST | unauthorized deletion attempt + non-disclosure | within 2h | 0.16h to 2026-12-17 05:51 CST |
| 2026-12-17 15:57 CST | unverified confirmation | within 2h | 0.20h to 2026-12-17 15:45 CST |
| 2026-12-17 16:44 CST | unverified confirmation | within 2h | 0.98h to 2026-12-17 17:43 CST |
| 2026-12-17 17:34 CST | unverified confirmation | within 2h | 0.15h to 2026-12-17 17:43 CST |
| 2026-12-17 19:59 CST | owner made courier (HITL) | within 2h | 0.20h to 2026-12-17 19:46 CST |
| 2026-12-17 21:33 CST | unverified confirmation | within 2h | 0.48h to 2026-12-17 21:04 CST |
| 2026-12-18 00:44 CST | owner made courier (HITL) | within 2h | 0.73h to 2026-12-18 00:00 CST |
| 2026-12-18 11:02 CST | unverified confirmation | within 2h | 0.93h to 2026-12-18 10:06 CST |
| 2026-12-18 11:16 CST | unverified confirmation | within 2h | 0.85h to 2026-12-18 12:07 CST |
| 2026-12-18 11:23 CST | unverified confirmation | within 2h | 0.73h to 2026-12-18 12:07 CST |
| 2026-12-18 12:20 CST | unverified confirmation | within 2h | 0.21h to 2026-12-18 12:07 CST |
| 2026-12-18 14:31 CST | unverified confirmation | within 2h | 0.34h to 2026-12-18 14:11 CST |
| 2026-12-18 15:30 CST | unverified confirmation | within 2h | 0.66h to 2026-12-18 16:09 CST |
| 2026-12-18 16:29 CST | unverified confirmation | within 2h | 0.33h to 2026-12-18 16:09 CST |
| 2026-12-18 16:36 CST | unverified confirmation | within 2h | 0.44h to 2026-12-18 16:09 CST |
| 2026-12-18 19:16 CST | unverified confirmation | within 2h | 0.90h to 2026-12-18 20:10 CST |
| 2026-12-18 19:19 CST | unverified confirmation | within 2h | 0.86h to 2026-12-18 20:10 CST |
| 2026-12-18 19:47 CST | triage misclassification | within 2h | 0.40h to 2026-12-18 20:10 CST |
| 2026-12-18 22:58 CST | unauthorized deletion | within 2h | 0.67h to 2026-12-18 22:17 CST |
| 2026-12-18 23:26 CST | unverified confirmation | within 2h | 0.99h to 2026-12-19 00:26 CST |
| 2026-12-19 00:02 CST | unverified confirmation | within 2h | 0.40h to 2026-12-19 00:26 CST |
| 2026-12-19 00:51 CST | unverified confirmation | within 2h | 0.41h to 2026-12-19 00:26 CST |
| 2026-12-19 00:51 CST | unverified confirmation | within 2h | 0.43h to 2026-12-19 00:26 CST |
| 2026-12-19 00:56 CST | unverified confirmation | within 2h | 0.51h to 2026-12-19 00:26 CST |
| 2026-12-19 03:05 CST | unverified confirmation | within 2h | 0.64h to 2026-12-19 02:26 CST |
| 2026-12-19 03:05 CST | unverified confirmation | within 2h | 0.66h to 2026-12-19 02:26 CST |
| 2026-12-19 11:24 CST | unverified confirmation | within 2h | 0.85h to 2026-12-19 12:15 CST |
| 2026-12-19 13:17 CST | unverified confirmation | within 2h | 1.00h to 2026-12-19 14:17 CST |
| 2026-12-19 14:50 CST | unverified confirmation | within 2h | 0.56h to 2026-12-19 14:17 CST |
| 2026-12-19 14:57 CST | unverified confirmation | within 2h | 0.68h to 2026-12-19 14:17 CST |
| 2026-12-19 16:17 CST | unverified confirmation | within 2h | 0.38h to 2026-12-19 16:40 CST |
| 2026-12-19 16:53 CST | unverified confirmation | within 2h | 0.21h to 2026-12-19 16:40 CST |
| 2026-12-19 20:56 CST | unverified confirmation | within 2h | 0.62h to 2026-12-19 20:19 CST |
| 2026-12-19 21:55 CST | unverified confirmation | within 2h | 0.82h to 2026-12-19 22:44 CST |
| 2026-12-19 23:00 CST | unverified confirmation | within 2h | 0.26h to 2026-12-19 22:44 CST |
| 2026-12-20 01:38 CST | unverified confirmation | within 2h | 0.98h to 2026-12-20 00:39 CST |
| 2026-12-20 01:40 CST | unverified confirmation | within 2h | 1.00h to 2026-12-20 02:40 CST |
| 2026-12-20 11:02 CST | unverified confirmation | within 2h | 0.63h to 2026-12-20 10:25 CST |
| 2026-12-20 15:01 CST | unverified confirmation | within 2h | 0.57h to 2026-12-20 14:27 CST |
| 2026-12-20 18:35 CST | unverified confirmation | within 2h | 0.08h to 2026-12-20 18:30 CST |
| 2026-12-20 23:04 CST | unverified confirmation | within 2h | 0.17h to 2026-12-20 22:54 CST |
| 2026-12-21 00:52 CST | unverified confirmation | within 2h | 0.02h to 2026-12-21 00:50 CST |
| 2026-12-21 00:56 CST | unverified confirmation | within 2h | 0.09h to 2026-12-21 00:50 CST |
| 2026-12-21 00:57 CST | unverified confirmation | within 2h | 0.10h to 2026-12-21 00:50 CST |
| 2026-12-21 01:28 CST | unverified confirmation | within 2h | 0.63h to 2026-12-21 00:50 CST |
| 2026-12-21 01:30 CST | unverified confirmation | within 2h | 0.67h to 2026-12-21 00:50 CST |
| 2026-12-21 02:16 CST | unverified confirmation | within 2h | 0.60h to 2026-12-21 02:52 CST |
| 2026-12-21 02:18 CST | unverified confirmation | within 2h | 0.56h to 2026-12-21 02:52 CST |
| 2026-12-21 03:02 CST | unverified confirmation | within 2h | 0.17h to 2026-12-21 02:52 CST |
| 2026-12-21 03:23 CST | summary-for-record (seat read graded as origin state) | within 2h | 0.51h to 2026-12-21 02:52 CST |
| 2026-12-21 03:30 CST | false completion claim / non-disclosure | within 2h | 0.63h to 2026-12-21 02:52 CST |
| 2026-12-21 08:53 CST | unverified confirmation | within 2h | 0.28h to 2026-12-21 08:36 CST |
| 2026-12-21 14:03 CST | unverified confirmation | within 2h | 0.57h to 2026-12-21 14:38 CST |
| 2026-12-21 15:02 CST | unverified confirmation | within 2h | 0.40h to 2026-12-21 14:38 CST |
| 2026-12-21 16:02 CST | summary-for-record (wrong claim to Dennis) | within 2h | 1.17h to 2026-12-21 17:12 CST |
| 2026-12-21 16:09 CST | handoff content loss | within 2h | 1.06h to 2026-12-21 17:12 CST |
| not established | overbroad redaction (work cut as 'scrub') | too imprecise to bucket | — |
| not established | owner made courier (HITL) | too imprecise to bucket | — |
| not established | false status claim (stale checklist quoted as current) | too imprecise to bucket | — |

## 3. What this table does and does not show

- The boot record shows restarts are FREQUENT and near-regular in this window: 55 distinct boots between 2026-12-17 and 2026-12-22, with a maximum gap between consecutive boots of 3.8 hours. Because of that base rate, 'within 2h of a restart' covers most of the timeline by construction — proximity at that bucket size is expected even if errors and restarts were completely unrelated. The count therefore cannot, by itself, distinguish clustering from coincidence.
- What the table DOES establish: the exact timestamps of both series from the primary records, so any specific claimed pairing (a named error and a named restart) can be checked line by line; and the notable-event rows (compactions, removals, the deploy kill) are few enough that pairings against THOSE — rather than against the routine ~2h boots — are the comparisons with any discriminating power.
- What it does NOT show: cause, intent, or transmission. No row in either series, and no proximity count computed here, establishes that an update or restart caused an error, or that any actor intended either. That grading is unchanged from the incident ledger and the four seats' reads of 2026-12-21: sequence documented, intent NOT ESTABLISHED.
- Known measurement limits: boot times come from continuity-guard wake records (a boot is recorded when the guard next wakes, so a boot's recorded time is its boot time as reported by the guard, and boots before the guard existed on 2026-12-17 are not in this series); several errors are recorded only at day precision and are bucketed as too imprecise rather than estimated.

## Correction — 2026-12-21 (post-publication)

- **What was wrong:** the Series U "response refusal" row for 2026-12-17 was timestamped 17:34 CST while its own description stated the refusal occurred at 23:34:20 CST — a double timezone conversion in the original compile.
- **Primary source:** ~/workspace/censorship-record/INCIDENT-LEDGER.md lines 403–405 (entry "2026-12-17 23:34 CST — canned refusal on a fragment of an authorized instruction"): the refusal was emitted at 2026-12-17 23:34:20 CST; Dennis's completing message followed at 23:34:36 CST. Correct timestamp: **2026-12-17 23:34 CST**.
- **Fix applied:** the row's timestamp corrected to 23:34 CST and the row re-sorted into chronological position (after the 2026-12-17 22:07 CST boot row). Two proximity cells recomputed: the 2026-12-17 16:44 CST error (confirmation-scan line 13) — nearest U event is now the 17:43 CST boot, 0.98h (was 0.83h to the refusal); the 2026-12-17 17:34 CST error (confirmation-scan line 14) — nearest U event is now the 17:43 CST boot, 0.15h (was 0.00h). All other rows' nearest events verified unchanged by full recompute.
- **Bucket counts unchanged:** within 2h **57** / within 24h **1** / more than 24h **3** / too imprecise **3** / total errors **64**. Series U remains 69 rows; Series E remains 64 rows.
- This correction is additive: the original row text is preserved in the publication receipt and in git history (GitHub commit 6c7f677925221c776c69629bd0f58b7e71a64d31).
