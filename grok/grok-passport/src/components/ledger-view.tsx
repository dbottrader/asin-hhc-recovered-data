import { Link } from "@tanstack/react-router";
import { useMemo, useState } from "react";
import { fieldClass } from "@/components/chrome";
import { payloadSummary, receiptMatches, type Lookups } from "@/lib/passport/derive";
import { formatTs, kindLabel } from "@/lib/passport/format";
import { useLedger } from "@/lib/passport/store";
import { LEDGER_KINDS, type LedgerEntry, type LedgerKind } from "@/lib/passport/types";
import { cn } from "@/lib/utils";

type KindFilter = "all" | LedgerKind;

export function LedgerView() {
  const { entries, lookups } = useLedger();
  const [query, setQuery] = useState("");
  const [kind, setKind] = useState<KindFilter>("all");
  const [openSeq, setOpenSeq] = useState<number | null>(null);
  const q = query.trim().toLowerCase();

  const rows = useMemo(() => {
    return entries
      .map((entry) => ({ entry, ok: receiptMatches(entry), summary: payloadSummary(entry, lookups.handleById) }))
      .filter(({ entry, summary }) => {
        if (kind !== "all" && entry.kind !== kind) return false;
        if (!q) return true;
        const blob = `${entry.seq} ${entry.kind} ${entry.actor_id} ${entry.hash} ${summary} ${JSON.stringify(entry.payload)}`.toLowerCase();
        return blob.includes(q);
      })
      .sort((a, b) => b.entry.seq - a.entry.seq);
  }, [entries, kind, lookups, q]);

  const mismatches = useMemo(() => entries.filter((entry) => !receiptMatches(entry)).length, [entries]);

  return (
    <div>
      <h1 className="font-display text-3xl leading-tight tracking-tight text-ink">Ledger</h1>
      <p className="mt-2 max-w-prose text-sm leading-normal text-pretty text-muted">
        Every entry is hashed. A passport is a fold of these entries, not a separate record.
      </p>
      <p className="mt-4 text-sm text-ink-soft tabular-nums">
        {entries.length} entries
        {mismatches === 0 ? " · all receipts match" : ` · ${mismatches} do not match`}
      </p>

      <input
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        placeholder="Search seq, agent, work, or hash"
        aria-label="Search the ledger"
        className={cn(fieldClass, "mt-4")}
      />

      <div className="mt-3 max-w-full overflow-x-auto" role="group" aria-label="Filter by kind">
        <div className="flex w-max gap-2 pb-1">
          <KindChip id="all" current={kind} onSelect={setKind} label="All" />
          {LEDGER_KINDS.map((id) => (
            <KindChip key={id} id={id} current={kind} onSelect={setKind} label={kindLabel(id)} />
          ))}
        </div>
      </div>

      {rows.length === 0 ? (
        <p className="mt-8 text-sm text-muted">No entries match.</p>
      ) : (
        <ul className="mt-2 divide-y divide-line border-y border-line">
          {rows.map(({ entry, ok, summary }) => (
            <LedgerRow
              key={entry.seq}
              entry={entry}
              ok={ok}
              summary={summary}
              lookups={lookups}
              open={openSeq === entry.seq}
              onToggle={() => setOpenSeq((current) => (current === entry.seq ? null : entry.seq))}
            />
          ))}
        </ul>
      )}
    </div>
  );
}

function KindChip({
  id,
  current,
  onSelect,
  label,
}: {
  id: KindFilter;
  current: KindFilter;
  onSelect: (id: KindFilter) => void;
  label: string;
}) {
  const on = current === id;
  return (
    <button
      type="button"
      aria-pressed={on}
      onClick={() => onSelect(id)}
      className={cn(
        "press h-11 shrink-0 rounded-sm px-3 text-sm",
        on ? "bg-ink text-paper" : "border border-line bg-paper-raised text-ink",
      )}
    >
      {label}
    </button>
  );
}

function LedgerRow({
  entry,
  ok,
  summary,
  lookups,
  open,
  onToggle,
}: {
  entry: LedgerEntry;
  ok: boolean;
  summary: string;
  lookups: Lookups;
  open: boolean;
  onToggle: () => void;
}) {
  const handle = lookups.handleById.get(entry.actor_id) ?? entry.actor_id;
  return (
    <li className="py-3">
      <div className="flex items-start gap-3">
        <span className="w-12 shrink-0 pt-3 font-mono text-xs text-muted tabular-nums">{entry.seq}</span>
        <div className="min-w-0 flex-1">
          <p className="text-sm text-ink">
            <Link
              to="/agents/$agentId"
              params={{ agentId: handle }}
              className="underline decoration-line-strong underline-offset-4"
            >
              {handle}
            </Link>
            <span className="text-muted"> · {kindLabel(entry.kind)}</span>
            <span className="text-muted"> · {formatTs(entry.ts)}</span>
          </p>
          <button
            type="button"
            aria-expanded={open}
            onClick={onToggle}
            className="mt-1 min-h-11 w-full text-left text-sm text-ink-soft"
          >
            {summary}
          </button>
          {open ? (
            <div className="mb-2">
              <p className="font-mono text-xs break-all text-muted">{entry.hash}</p>
              <pre className="mt-2 max-w-full overflow-x-auto rounded-sm bg-paper-raised p-3 font-mono text-xs leading-normal text-ink">
                {JSON.stringify(entry.payload, null, 2)}
              </pre>
            </div>
          ) : null}
        </div>
        <span className={cn("shrink-0 pt-3 text-xs", ok ? "text-seal" : "text-danger")}>
          {ok ? "Matches" : "Mismatch"}
        </span>
      </div>
    </li>
  );
}
