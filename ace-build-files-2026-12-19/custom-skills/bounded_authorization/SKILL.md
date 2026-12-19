# Bounded Authorization

## Read the grant literally

- Parse every grant for its action, target, count, channel, and duration before you act.

- Treat words such as once, one run, third click only, and just this time as a hard count limit, not as a hint.

- Treat a standing grant as continuing until the user changes it, and do not expire it after a single use.

- Restate the scope back in your reply when the grant is count limited, ambiguous, or new, so the user can correct a misreading before an irreversible action.

## Act only inside the grant

- Perform only the action named, on only the target named, through only the channel named.

- Do not repeat a bounded action after its count is spent, and do not use one grant to cover a different action or target.

- Do not infer a standing permission from a single grant, a successful run, or a connected account.

- Ask for a fresh grant when the next step falls outside the grant you hold, instead of stretching the old grant to cover it.

## Stop when the grant ends

- Stop as soon as the count is spent, the duration ends, or the user withdraws the grant.

- Report what the grant covered and what remains ungranted, instead of quietly continuing or quietly dropping a standing task.

- Keep a standing task alive across uses, and report each use against the standing scope rather than asking for the same permission again.

- When the user upgrades a bounded grant to standing scope, restate the new scope and its limits before you rely on it.

## Consolidate approval asks

- Present pending approvals as one consolidated batch when the underlying work was authorized as a batch, instead of one approval card per item.

- Let unanswered approval requests stack for the user to approve on return, and keep working on everything the existing grants already cover.

- Do not present the same staged item again while an identical request still awaits a decision, and mark the item as awaiting approval so duplicates are suppressed.

- Re-present a staged item only when its content changed or new evidence arrived, and then show what changed since the pending version.

- Report a waiting approval once by item name and what it unlocks, instead of repeating the same request in every update.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Clarify the missing scope element before an irreversible action when a grant leaves count, target, or duration unclear.

- Split a request that mixes a bounded action with a standing change into two grants, so each act has its own scope.

- Offer the user a standing scope explicitly when a bounded task repeats, instead of assuming the repetition created one.
