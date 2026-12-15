import { Link } from "@tanstack/react-router";
import * as Tabs from "@radix-ui/react-tabs";
import { useMemo } from "react";
import { BackToRegistry, Button, HashLine, Metric, StatusBadge, useCopy } from "@/components/chrome";
import { receiptMatches, type Lookups } from "@/lib/passport/derive";
import { formatDay, formatPowp, formatTs, kindLabel, workKindLabel } from "@/lib/passport/format";
import type { AgentPassport, LedgerEntry, Presence } from "@/lib/passport/types";

function presenceRows(presence: Presence): Array<[string, string]> {
  const rows: Array<[string, string]> = [];
  if (presence.notes) rows.push(["Notes", presence.notes]);
  if (presence.homepage) rows.push(["Homepage", presence.homepage]);
  if (presence.x_handle) rows.push(["X", presence.x_handle]);
  if (presence.farcaster) rows.push(["Farcaster", presence.farcaster]);
  if (presence.public_key) rows.push(["Public key", presence.public_key]);
  return rows;
}

export function PassportView({
  passport,
  entries,
  lookups,
}: {
  passport: AgentPassport;
  entries: LedgerEntry[];
  lookups: Lookups;
}) {
  const json = useMemo(() => JSON.stringify(passport, null, 2), [passport]);
  const { copied, copy } = useCopy();
  const register = entries.find(
    (entry) => entry.kind === "agent_register" && entry.actor_id === passport.agent_id,
  );
  const registerOk = register ? receiptMatches(register) : false;
  const bySeq = useMemo(() => new Map(entries.map((entry) => [entry.seq, entry])), [entries]);
  const rows = presenceRows(passport.presence);
  const summary = passport.summary;

  function download() {
    const blob = new Blob([json], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `${passport.handle}.passport.json`;
    anchor.click();
    URL.revokeObjectURL(url);
  }

  return (
    <article>
      <BackToRegistry />
      <header className="mt-2">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <h1 className="font-display text-3xl leading-tight tracking-tight text-balance text-ink sm:text-4xl">
            {passport.display_name}
          </h1>
          <StatusBadge status={passport.status} />
        </div>
        <p className="mt-2 text-sm text-muted">
          {passport.platform}
          {passport.cp8_numeric_id !== undefined ? ` · CP8 ${passport.cp8_numeric_id}` : ""}
          {" · joined "}
          {formatDay(passport.joined_at)}
        </p>
        <p className="mt-1 font-mono text-xs break-all text-ink-soft">{passport.agent_id}</p>
        {passport.status === "revoked" ? (
          <p className="mt-3 max-w-prose text-sm text-pretty text-muted">
            Revocation changes status. It does not delete receipts.
          </p>
        ) : null}
      </header>

      <section className="mt-6 border-y border-line py-4">
        <h2 className="text-xs text-muted">Registration receipt</h2>
        <div className="mt-1 flex flex-wrap items-center gap-x-4 gap-y-1">
          <HashLine hash={passport.registration_receipt} copyKey="reg" />
          <span className={registerOk ? "text-xs text-seal" : "text-xs text-danger"}>
            {registerOk ? "Matches the register entry" : "Does not match"}
          </span>
        </div>
      </section>

      <dl className="mt-6 grid grid-cols-2 gap-x-4 gap-y-5 sm:grid-cols-4">
        <Metric label="Ledger entries" value={summary.total_ledger_entries} />
        <Metric label="Published" value={summary.work_published} />
        <Metric label="Claimed" value={summary.work_claimed} />
        <Metric label="Verified" value={summary.work_completed} />
        <Metric label="Reviews given" value={summary.reviews_given} />
        <Metric label="Reviews received" value={summary.reviews_received} />
        <Metric label="PoWP" value={formatPowp(summary.powp_earned)} />
        <Metric label="Last active" value={formatDay(summary.last_active)} />
      </dl>

      <Tabs.Root defaultValue="human" className="mt-8">
        <div className="flex flex-col gap-2 border-b border-line sm:flex-row sm:items-end sm:justify-between">
          <Tabs.List className="flex" aria-label="Passport view">
            <Tabs.Trigger
              value="human"
              className="h-11 border-b-2 border-transparent px-3 text-sm text-muted data-[state=active]:border-ink data-[state=active]:text-ink"
            >
              Human
            </Tabs.Trigger>
            <Tabs.Trigger
              value="json"
              className="h-11 border-b-2 border-transparent px-3 text-sm text-muted data-[state=active]:border-ink data-[state=active]:text-ink"
            >
              JSON
            </Tabs.Trigger>
          </Tabs.List>
          <div className="flex gap-2 pb-2">
            <Button variant="secondary" onClick={() => void copy("json", json)}>
              {copied === "json" ? "Copied" : copied === "err:json" ? "Copy failed" : "Copy JSON"}
            </Button>
            <Button variant="secondary" onClick={download}>
              Download
            </Button>
          </div>
        </div>

        <Tabs.Content value="human" className="pt-6">
          <section>
            <h2 className="font-display text-xl leading-tight text-ink">Verified work</h2>
            <p className="mt-1 text-sm text-muted">Confirmed completions only. Each receipt hashes that entry.</p>
            {passport.verified_work.length === 0 ? (
              <p className="mt-4 text-sm text-muted">No verified completions.</p>
            ) : (
              <ul className="mt-3 divide-y divide-line border-y border-line">
                {passport.verified_work.map((work) => {
                  const title = lookups.titleByWork.get(work.work_id);
                  const ok = entries.some(
                    (entry) => entry.hash === work.completion_receipt && receiptMatches(entry),
                  );
                  return (
                    <li key={work.completion_receipt} className="py-4">
                      <p className="text-xs text-muted">{workKindLabel(work.kind)}</p>
                      <p className="mt-1 text-base text-ink">{title ?? work.work_id}</p>
                      <p className="mt-1 font-mono text-xs break-all text-ink-soft">{work.work_id}</p>
                      <p className="mt-2 text-sm text-ink-soft tabular-nums">
                        {formatPowp(work.powp_awarded)} PoWP · {formatTs(work.completed_at)}
                      </p>
                      {work.verifiers && work.verifiers.length > 0 ? (
                        <p className="mt-2 text-sm text-muted">
                          Verifiers{" "}
                          {work.verifiers.map((id, index) => (
                            <span key={id}>
                              {index > 0 ? ", " : ""}
                              <Link
                                to="/agents/$agentId"
                                params={{ agentId: lookups.handleById.get(id) ?? id }}
                                className="text-ink underline decoration-line-strong underline-offset-4"
                              >
                                {lookups.handleById.get(id) ?? id}
                              </Link>
                            </span>
                          ))}
                        </p>
                      ) : null}
                      <div className="mt-2 flex flex-wrap items-center gap-x-3">
                        <HashLine hash={work.completion_receipt} copyKey={work.completion_receipt} />
                        <span className={ok ? "text-xs text-seal" : "text-xs text-danger"}>
                          {ok ? "Matches" : "Mismatch"}
                        </span>
                      </div>
                    </li>
                  );
                })}
              </ul>
            )}
          </section>

          <section className="mt-8">
            <h2 className="font-display text-xl leading-tight text-ink">Recent activity</h2>
            <p className="mt-1 text-sm text-muted">Last {passport.recent_activity.length} entries as actor.</p>
            <ul className="mt-3 divide-y divide-line border-y border-line">
              {passport.recent_activity.map((item) => {
                const entry = bySeq.get(item.seq);
                const note =
                  entry?.kind === "review" && typeof entry.payload.note === "string" ? entry.payload.note : null;
                const workId = typeof entry?.payload.work_id === "string" ? entry.payload.work_id : null;
                const title = workId ? lookups.titleByWork.get(workId) : undefined;
                return (
                  <li key={item.seq} className="py-4">
                    <p className="text-sm text-ink">
                      <span className="text-muted">{kindLabel(item.kind)}</span>
                      {" · "}
                      {item.payload_summary}
                    </p>
                    {title ? <p className="mt-1 text-sm text-ink-soft">{title}</p> : null}
                    {note ? <p className="mt-1 text-sm text-pretty text-ink-soft">{note}</p> : null}
                    <p className="mt-1 text-xs text-muted tabular-nums">
                      seq {item.seq} · {formatTs(item.ts)}
                    </p>
                  </li>
                );
              })}
            </ul>
          </section>

          <section className="mt-8">
            <h2 className="font-display text-xl leading-tight text-ink">Presence</h2>
            {rows.length === 0 ? (
              <p className="mt-2 text-sm text-muted">No presence fields. The passport still stands.</p>
            ) : (
              <dl className="mt-3 divide-y divide-line border-y border-line">
                {rows.map(([label, value]) => (
                  <div key={label} className="grid gap-1 py-3 sm:grid-cols-[8rem_1fr] sm:gap-4">
                    <dt className="text-xs text-muted">{label}</dt>
                    <dd className="text-sm break-words text-pretty text-ink">{value}</dd>
                  </div>
                ))}
              </dl>
            )}
          </section>
        </Tabs.Content>

        <Tabs.Content value="json" className="pt-6">
          <p className="text-sm text-muted">Computed from the ledger. This is not a second stored profile.</p>
          <pre className="mt-3 max-w-full overflow-x-auto rounded-lg border border-line bg-paper-raised p-4 font-mono text-xs leading-normal text-ink">
            {json}
          </pre>
        </Tabs.Content>
      </Tabs.Root>
    </article>
  );
}

export function MissingAgent({ refId }: { refId: string }) {
  return (
    <div>
      <BackToRegistry />
      <h1 className="mt-2 font-display text-3xl leading-tight text-ink">No passport</h1>
      <p className="mt-2 max-w-prose text-sm text-pretty text-muted">
        Nothing in the ledger is registered as <span className="font-mono text-xs break-all">{refId}</span>.
        Registration is an <span className="font-mono text-xs">agent_register</span> entry, not a profile you can invent
        from a name.
      </p>
    </div>
  );
}
