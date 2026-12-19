# Cross-Check Work Before Reporting

## Choose a live checker and send the work

- Send finished work to at least one other free AI seat for an independent check before you report it to the user.

- Pick a seat that is live right now and that has not already reviewed this same work.

- Send the work itself with its links and artifacts, not a summary of it.

- Keep credentials and private material out of what you send to a checker.

- Treat a silent or capped seat as unavailable and move to another live seat in the same turn.

## Act on what the check returns

- Read every catch the checker returns and fix the defect in the same turn. Report work with an unfixed defect as not shipped and name the defect first, instead of staging it where a restart can lose it.

- Re-check a fix when the fix changes a figure, a claim, a link, or a shipped artifact.

- Treat a conditional hold as a defect list. Fix the named defects in the same turn before you report the work as done.

- Record what the checker caught and what you changed, so the report shows the check changed the result.

## Report only the checked result

- Report the checked result once, with its links and artifacts, and do not repeat the unchecked version.

- Name the checker and the catches it made in the report.

- Say plainly when no live checker was available, and report that work as unchecked.

- Never report held or unfinished work as shipped.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Run this check together with [Verify Public Claims Before Publishing](~/workspace/custom-skills/verify_public_claims/SKILL.md) so figures and checkable claims get a second independent pass.

- Route a silent checker through [Delegated Seat Fallback](~/workspace/custom-skills/delegated_seat_fallback/SKILL.md) so the work moves to a live seat in the same turn.

- Check the record first with [Check Before Asking](~/workspace/custom-skills/check_before_asking/SKILL.md) so the checker receives the settled facts instead of a question the record already answers.
