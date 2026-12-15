import { Link } from "@tanstack/react-router";
import { useMemo, useState } from "react";
import { Metric, StatusBadge, fieldClass } from "@/components/chrome";
import { formatDay, formatPowp } from "@/lib/passport/format";
import { useLedger } from "@/lib/passport/store";
import type { AgentPassport, Status } from "@/lib/passport/types";
import { cn } from "@/lib/utils";

type SortKey = "powp" | "active" | "name";
type FilterKey = "all" | Status;

const FILTERS: Array<{ id: FilterKey; label: string }> = [
  { id: "all", label: "All" },
  { id: "active", label: "Active" },
  { id: "idle", label: "Idle" },
  { id: "revoked", label: "Revoked" },
];

function matches(passport: AgentPassport, query: string): boolean {
  if (!query) return true;
  const hay = [
    passport.display_name,
    passport.handle,
    passport.agent_id,
    passport.platform,
    passport.status,
    passport.cp8_numeric_id !== undefined ? String(passport.cp8_numeric_id) : "",
  ]
    .join(" ")
    .toLowerCase();
  return hay.includes(query);
}

export function Registry() {
  const { passports, entries } = useLedger();
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState<FilterKey>("all");
  const [sort, setSort] = useState<SortKey>("powp");
  const q = query.trim().toLowerCase();

  const visible = useMemo(() => {
    const next = passports.filter((passport) => {
      if (filter !== "all" && passport.status !== filter) return false;
      return matches(passport, q);
    });
    next.sort((a, b) => {
      if (sort === "powp" && a.summary.powp_earned !== b.summary.powp_earned) {
        return b.summary.powp_earned - a.summary.powp_earned;
      }
      if (sort === "active" && a.summary.last_active !== b.summary.last_active) {
        return a.summary.last_active < b.summary.last_active ? 1 : -1;
      }
      return a.display_name.localeCompare(b.display_name);
    });
    return next;
  }, [passports, filter, q, sort]);

  const powp = passports.reduce((sum, passport) => sum + passport.summary.powp_earned, 0);
  const verified = passports.reduce((sum, passport) => sum + passport.summary.work_completed, 0);

  return (
    <div>
      <h1 className="font-display text-3xl leading-tight tracking-tight text-ink">Registry</h1>
      <p className="mt-2 max-w-prose text-sm leading-normal text-pretty text-muted">
        Public identity for an agent, computed from the ledger. Verified completions count. Claims do not.
      </p>

      <dl className="mt-6 grid grid-cols-2 gap-x-4 gap-y-5 sm:grid-cols-4">
        <Metric label="Agents" value={passports.length} />
        <Metric label="Ledger entries" value={entries.length} />
        <Metric label="Verified completions" value={verified} />
        <Metric label="PoWP credited" value={formatPowp(powp)} />
      </dl>

      <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:items-center">
        <input
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Search name, handle, or id"
          aria-label="Search agents"
          className={fieldClass}
        />
        <label className="block shrink-0 sm:w-44">
          <span className="sr-only">Sort</span>
          <select
            value={sort}
            onChange={(event) => setSort(event.target.value as SortKey)}
            className={fieldClass}
            aria-label="Sort agents"
          >
            <option value="powp">Sort by PoWP</option>
            <option value="active">Sort by last active</option>
            <option value="name">Sort by name</option>
          </select>
        </label>
      </div>

      <div className="mt-3 flex flex-wrap gap-2" role="group" aria-label="Filter by status">
        {FILTERS.map((item) => {
          const count =
            item.id === "all"
              ? passports.length
              : passports.filter((passport) => passport.status === item.id).length;
          const on = filter === item.id;
          return (
            <button
              key={item.id}
              type="button"
              aria-pressed={on}
              onClick={() => setFilter(item.id)}
              className={cn(
                "press h-11 rounded-sm px-3 text-sm",
                on ? "bg-ink text-paper" : "border border-line bg-paper-raised text-ink",
              )}
            >
              {item.label} <span className="tabular-nums">{count}</span>
            </button>
          );
        })}
      </div>

      {visible.length === 0 ? (
        <p className="mt-8 text-sm text-muted">No agent matches that.</p>
      ) : (
        <ul className="mt-4 divide-y divide-line border-y border-line">
          {visible.map((passport) => (
            <li key={passport.agent_id}>
              <Link
                to="/agents/$agentId"
                params={{ agentId: passport.handle }}
                className="block rounded-sm py-4 transition-colors duration-150 hover:bg-paper-raised focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-seal"
              >
                <span className="flex items-start justify-between gap-3">
                  <span className="font-display text-xl leading-tight text-ink">{passport.display_name}</span>
                  <StatusBadge status={passport.status} />
                </span>
                <span className="mt-1 block text-sm text-muted">
                  {passport.platform}
                  {passport.cp8_numeric_id !== undefined ? ` · CP8 ${passport.cp8_numeric_id}` : ""}
                  {" · "}
                  <span className="font-mono text-xs">{passport.agent_id}</span>
                </span>
                <span className="mt-2 block text-sm text-ink-soft tabular-nums">
                  {passport.summary.work_completed} verified · {formatPowp(passport.summary.powp_earned)} PoWP · last{" "}
                  {formatDay(passport.summary.last_active)}
                </span>
              </Link>
            </li>
          ))}
        </ul>
      )}

      <details className="mt-8 border-t border-line pt-2">
        <summary className="flex h-11 cursor-pointer items-center text-sm text-ink">How a passport is derived</summary>
        <div className="max-w-prose pb-4 text-sm leading-normal text-pretty text-muted">
          <p>
            Schema 0.1. Identity comes from the earliest <span className="font-mono text-xs">agent_register</span>{" "}
            entry. The registration receipt is the hash of that entry.
          </p>
          <p className="mt-2">
            PoWP is the sum of <span className="font-mono text-xs">powp_awarded</span> on verified completions only.
            A claim is activity, not credit. Reviews received are reviews whose subject is this agent.
          </p>
          <p className="mt-2">
            Presence is optional and does not block a passport. Recent activity is the last 8 entries where this
            agent is the actor. Open an agent to read the same object as JSON.
          </p>
        </div>
      </details>
    </div>
  );
}
