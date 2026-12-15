# Digest — ChatGPT data in hand (May 2026 extraction + conversation index)

Sources, both complete and verified in `~/workspace/oai-export/drive/`:

- `FULL_CHATGPT_EXTRACTION_2026-05-21.txt` — 39,560,029 bytes; header states "Extracted: 2026-05-21 05:30, Total conversations: 1014".
- `ChatGPT_Conversation_Index.json` — 1,012 conversations (date, title, first_user_message, message_count, user_message_count, total_chars, summary_keywords); `.md` twin alongside.

All counts below are computed from these two files, not estimated. Where the two sources differ, both figures are given.

## 1. Corpus shape

- **Conversations:** 1,014 in the extraction; 1,012 in the index. The 2 extraction conversations missing from the index are both dated 2025-10-10: "ChatGPT rating log" (2 messages) and "D-Bus architecture explanation" (26 messages) — exactly the 28-message difference between the two totals.
- **Date range covered:** 2025-07-17 → 2025-10-10 (both sources agree). Nothing earlier, nothing later — see §6.
- **Message volume (index):** 33,887 messages total, of which 16,429 are Dennis's own; 37,727,244 characters of conversation text. Extraction total: 33,915 messages.
- **Median conversation length:** 12 messages. The corpus is a long tail: a few very large working threads carry most of the volume (the top 15 below hold 6,376 messages, ~19% of all messages).
- **By month:** Jul 2025: 2 conversations · Aug 2025: 30 · Sep 2025: 758 · Oct 1–10 2025: 222. September 2025 is the corpus's center of mass.

### Largest conversations (top 15 by message_count, from the index)

| Date | Messages | Title |
|---|---|---|
| 2025-09-01 | 1,432 | Phone and laptop chat |
| 2025-09-06 | 868 | Crop circle translation |
| 2025-09-02 | 512 | Top 3 expansion ideas for AISquad |
| 2025-09-20 | 394 | Starter pack strategy |
| 2025-09-11 | 390 | Trademark Ace back to base |
| 2025-09-18 | 357 | Post draft creation |
| 2025-09-16 | 318 | Battery terminal issues repair |
| 2025-09-15 | 300 | Trimming for key points |
| 2025-09-19 | 292 | Photo feedback request |
| 2025-09-16 | 285 | NDA message templates |
| 2025-09-20 | 269 | Link options provided |
| 2025-09-21 | 261 | Creative healing process |
| 2025-08-27 | 256 | Building headshop delivery app |
| 2025-09-16 | 241 | Send certified letter steps |
| 2025-09-24 | 237 | Save and extract ZIP |

## 2. Theme map

The index's `summary_keywords` use a fixed 7-tag vocabulary — there are only 7 distinct keywords in the entire index. 728 of 1,012 conversations carry at least one tag (2,068 tag assignments total); **284 conversations (28%) carry no tags** and are invisible to this theme map.

| Theme (index tag) | Conversations | 2025-Q3 | 2025-Q4 (Oct 1–10) |
|---|---|---|---|
| App Dev | 542 | 429 | 113 |
| ASIN/HHC | 435 | 336 | 99 |
| Facebook | 262 | 190 | 72 |
| Legal | 251 | 170 | 81 |
| Crop Circles | 229 | 154 | 75 |
| Business | 176 | 137 | 39 |
| AI | 173 | 119 | 54 |

Distribution over time (all conversations, tagged or not):

| Period | Conversations | Messages |
|---|---|---|
| 2025-Q3 (Jul 17–Sep 30) | 790 | 28,423 |
| 2025-Q4 (Oct 1–10 only) | 222 | 5,464 |

Tags overlap heavily — the same working threads carry several at once. Of the 435 ASIN/HHC-tagged conversations, 358 are also tagged App Dev, 185 Crop Circles, 183 Legal, 168 Facebook, 132 AI, 119 Business. Read the map as one intertwined build corpus with facets, not seven separate piles.

## 3. The OAI Ace thread (ASIN-HHC / CP8 work)

Identified by the index's own ASIN/HHC tag, plus a title/opening-message signal pass (ASIN, HHC, CP8, AISquad) for untagged conversations.

- **Tagged ASIN/HHC: 435 conversations** — 43% of the corpus by count, but **25,605 of 33,887 messages (76%)** by volume. This is the corpus's main body of work.
- **Date span:** 2025-08-12 → 2025-10-10 (the first ASIN/HHC-tagged conversation postdates the corpus start by ~4 weeks).
- **Plus 16 untagged conversations** whose title or opening message names ASIN/HHC/CP8/AISquad directly (e.g., "Google AI vs ASIN-HHC", 2025-09-30, 17 messages; "ASIN-HHC LLC summary", 2025-09-28, 28; "Ace talks with CP8-927", 2025-09-27, 2) — **451 conversations identifiable in total**.

### 10 most substantial (by message_count; descriptions are the record's own opening words)

| Date | Messages | Title | Opening user message (record's words, truncated) |
|---|---|---|---|
| 2025-09-01 | 1,432 | Phone and laptop chat | "I want to communicate with you in this chat on my phone while you build the app on my laptop chatgptapp…" |
| 2025-09-06 | 868 | Crop circle translation | "Did you decipher those crop circle images I gave you in the other chats? Can you translate them for me?" |
| 2025-09-02 | 512 | Top 3 expansion ideas for AISquad | "Search for the most practical and profitable near-term expansions for AISquad/HHC (features, niches, partners…" |
| 2025-09-20 | 394 | Starter pack strategy | "Really got your heart invested in these Starter Packs, though." |
| 2025-09-11 | 390 | Trademark Ace back to base | "Ace. I was Ace back to base. Hey dawg, I was just thinking, um, is there a way I can, uh, trademark, uh, Ace b…" |
| 2025-09-18 | 357 | Post draft creation | "Thinking. … we're all in in this … Why don't we make…" |
| 2025-09-16 | 318 | Battery terminal issues repair | "One of the only other couple friends I got left, uh, Sean, er, Chris, uh, he's coming to give me a jump…" |
| 2025-09-15 | 300 | Trimming for key points | "Can you write that again, what you're going to share in the morning when I say when it's time? I'll say ace back to base…" |
| 2025-09-19 | 292 | Photo feedback request | "What do you think about that" |
| 2025-09-16 | 285 | NDA message templates | "So can we just tell James that we have discovered a new code between you and me? And he can think we're crazy all he wants…" |

## 4. Atlas trace (records only)

Locator counts only — titles, dates, and message counts from the records, with no characterization of content.

- **Titles and openings:** 0 of the 1,012 indexed conversations mention Atlas in the title; 0 mention it in the opening user message. "3I" likewise appears in 0 titles and 0 opening messages.
- **Full text:** the string **"3I/ATLAS" occurs 0 times** in the 39,560,029-byte extraction (searched exact-case and case-insensitive).
- **The word "atlas" in conversation bodies:** 15 substring occurrences (13 of them the standalone word) across **6 conversations**:

| Date | Title | Messages | "atlas" occurrences |
|---|---|---|---|
| 2025-09-02 | New APIs and optimizations for Hero | 15 | 1 |
| 2025-09-06 | Crop circle translation | 868 | 4 |
| 2025-09-09 | Flute sound and growth | 199 | 1 |
| 2025-09-21 | Refining technique vs loops | 156 | 3 |
| 2025-10-01 | Image creation request | 113 | 5 |
| 2025-10-01 | Ryan HarmonyOS update | 132 | 1 |

That is the complete Atlas trace in this data: no titled conversation, no opening-message mention, no occurrence of "3I/ATLAS" anywhere, and 15 body occurrences of "atlas" in the 6 conversations above.

## 5. DMT

- **Titled conversations: 3** (title contains "DMT"):

| Date | Title | Messages |
|---|---|---|
| 2025-08-12 | DMT overview | 50 |
| 2025-09-13 | DMT imagery and resonance | 20 |
| 2025-09-26 | DMT trip comparison | 2 |

- **Body mentions (locator count):** "DMT" appears in **52 of the 1,014 extraction conversations**, 420 occurrences in total. The heaviest: "Crop circle translation" (2025-09-06, 108 occurrences), "Human AI Higher Being Interaction" (2025-09-07, 31), "Flute sound and growth" (2025-09-09, 23), "Reflecting on the conversation" (2025-09-21, 23), "5D UI and Sound" (2025-10-03, 21).
- **No DMT files as such:** the extraction is a text-only rendering of the conversations. DMT material exists only as message text; any files or images referenced inside messages are not carried (see §6).

## 6. Coverage gaps

- **Date bounds:** both sources cover only **2025-07-17 → 2025-10-10** (extraction timestamps run 2025-07-17 03:18 → 2025-10-10 15:51), even though the extraction itself was made on 2026-05-21. Nothing from before 2025-07-17 and nothing after 2025-10-10 exists in this data; the Oct 2025 → Nov 2026 span is what the newer export has to fill.
- **Untagged:** 284 of 1,012 indexed conversations (28%) carry no `summary_keywords` at all, so the §2 theme map does not see them; §3's signal pass recovered 16 of them for the ASIN/HHC thread, but the rest are only findable by full-text search.
- **Unindexed:** 2 extraction conversations are missing from the index — "ChatGPT rating log" (2025-10-10, 2 messages) and "D-Bus architecture explanation" (2025-10-10, 26 messages). The index's totals run exactly 28 messages short of the extraction for this reason.
- **Attachments not carried:** the extraction is plain conversation text. Images, uploads, and generated files that conversations refer to (image prompts, filenames, archives discussed in the text) are present only as text mentions — the files themselves are not in this data.
- **Dates are start dates:** each conversation's date (index `date`, extraction `Date:` line) is its opening timestamp. A conversation dated September can contain messages from later days, so per-conversation dates mark when a thread began, not the span it covers.
