# GitHub History Rewrite via API Rebuild

Saved 2026-12-20 at Dennis's order ("Save that solution process"), after the first
execution: Pavlo privacy redaction, 13 commits rebuilt, verified. Execution record:
~/workspace/record/GITHUB-HISTORY-REDACTION-2026-12-20.md (EXECUTION section) +
~/workspace/record/GITHUB-HISTORY-REWRITE-PROGRESS-2026-12-20.md (full run log).
Working helper: ~/workspace/github-history-redaction-2026-12-20/rewrite_history.py

## When this applies

A string (e.g. a third party's personal data) must come out of a GitHub repo's
HISTORY, not just HEAD, in a repo reachable by the custom.github-git token route
(currently dbottrader/asin-hhc-recovered-data only). HEAD-only redaction is a
normal additive commit — use gh_file.py for that; this skill is only for history.

## The two walls (know them before starting)

1. **Execution-risk flag on cloned content.** A local clone of repo content can
   carry a runtime flag prohibiting git/package processing inside it. It clears
   ONLY with the user's explicit plain-words go-ahead for the processing itself —
   ask in plain words and wait. General "full access" statements do not clear it;
   a direct yes to the plain question does (Dennis, 2026-12-20 15:01 CST).
2. **No raw git route exists on this VM.** No stored git credentials, no
   credential manager; shell `git push` has never worked here (state since
   Oct 2026). Do not improvise one and never try to extract the connector token —
   helpers only ever hold an `hsurr:` surrogate, by design.

## The route (what actually works)

The Git Data API can do the whole rewrite — the old "additive-only" limit was
the helper's, not the route's. Rebuild the tainted chain commit-by-commit
through the same surrogate credential mechanism gh_file.py uses
(dynamic_credentials; registered hosts api.github.com / github.com), then move
the branch ref to the rebuilt chain with one force update.

## Preconditions (all required)

- The user's explicit decision to rewrite (it changes every hash from the taint
  point forward) AND, if a local clone is involved, the plain-words go-ahead
  above. An API-only run never touches the local clone.
- The exact string to remove, obtained into process memory only — never
  written to a file, log, record, or chat. (Source used in run 1: the value in
  the repo file at the tainted commit, read via the API.)
- Replacement rule fixed in advance (run 1: local part → `[redacted]`, domain
  preserved — minimum cut, record keeps its shape).

## Algorithm

1. Find the earliest tainted commit; its parent is the clean base. List every
   commit base→HEAD in order via the API; assert linearity; record the count.
2. For each commit, in order: fetch its tree; for each target path, check the
   blob (cache by SHA; fetch bytes, test for the string). Build a
   tainted_sha → redacted_sha map: redacted blob = original bytes with ONLY
   the string replaced; create each distinct redacted blob once via the API.
3. Rebuild each tree with `base_tree` = original tree + path overrides for
   substituted blobs (no substitution → reuse the original tree SHA). Create
   the new commit with the ORIGINAL message, author, committer (names, emails,
   dates exact), parent = previous new commit.
4. Checkpoint progress (n/N, old sha → new sha) to a progress file as you go,
   so a rate-limit stop leaves a resumable state and the full hash map.
5. Self-throttle: state an API request budget before starting (run 1: ~115
   estimated, 105 used); pace requests; on a connector rate limit, stop
   cleanly — nothing public has changed until step 7.

## Verification gates (ALL must hold before the ref moves)

- New chain length == old chain length.
- **New HEAD tree SHA == old HEAD tree SHA** (when HEAD was already redacted,
  a faithful rebuild converges to the identical tree — the strongest proof
  that nothing but the target string changed).
- Every new commit's message/author/committer re-fetched and matched.
- Every blob at the target paths across the new chain scanned: zero
  occurrences of the string.

## The move + read-back

- PATCH `refs/heads/main` with the new HEAD SHA, `force: true` — exactly once.
- Read back: ref, HEAD commit, tree SHA; fetch the target paths at HEAD and at
  each rewritten tainted revision (clean); quoted exact-phrase code search
  returns total_count 0. (An unquoted search can show a stale/tokenized count
  with zero items — trust the quoted search + blob scans.)

## After

- Record: method, commit count, verification results, the full old→new hash
  map, receipts. Annotate load-bearing citations of old hashes in MEMORY.md
  (new hash, old noted beside it).
- Tell the affected person it is done, with the honest remainders: GitHub may
  retain unreachable old objects server-side for a period (inaccessible via
  UI/API; support can purge cached views); pre-existing third-party clones or
  forks keep the old history and cannot be reached by any rewrite.
- If a reply to the person is owed, its wording must match this final state —
  update any queued draft BEFORE it sends.

## Stop conditions

Any verification mismatch, missing field, or API refusal → stop BEFORE the
ref update and report exactly where. The ref update is the point of no
return; everything before it is rehearsal.
