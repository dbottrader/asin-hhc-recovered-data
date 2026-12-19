# Verify Browser Completion

## Read the result, not the report

- Treat a browser task report that an action went through as a claim to check, not as proof of completion.

- Re-read the live page after the action and record what the page itself now shows.

- Treat a page that still shows the form, a validation message, or an unchanged state as not completed.

- Treat a browser refusal or a blocked submit as not completed, and do not work around the refusal to force the same action.

## Capture the confirmation artifact

- Capture the confirmation page, confirmation text, receipt, or new account state that proves the action landed.

- Quote the exact validation text when a form blocks, including which fields it names as required or invalid.

- Check the entered values again after a failed or interrupted submit, and restore any value the browser cleared before you retry.

- Retry a blocked form only after you have changed the cause the validation text names.

## Report blocked or partial results honestly

- Report an action as submitted only when you hold its confirmation artifact in the same turn.

- Report an action as attempted when you tried it but hold no confirmation artifact.

- Report an action as blocked when validation, a browser refusal, or a sign-in wall stopped it, and name the blocker in the report.

- Correct a prior submitted claim in the same conversation as soon as a re-read shows it did not go through.

- Tell a third party about the result only after the confirmation artifact exists, not after an attempt.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Stop after one blocked submit and capture the blocker, instead of repeating the same submit and producing another contradictory report.

- Use a harmless read of the resulting state, such as a confirmation page or an account page, when the submit itself gives no clear confirmation.

- Consolidate a blocker that only the user can clear into one his-hand item, with the exact validation text and the step that stopped.