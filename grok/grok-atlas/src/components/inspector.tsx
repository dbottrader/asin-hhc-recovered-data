import { formatSpan, yearToBp } from "@/lib/analysis/receipts";
import { CLASS_META, LEVEL_META, type EvidenceEvent } from "@/lib/data/types";
import { ClassMark } from "@/components/class-chip";
import { ProtocolStrip } from "@/components/protocol";

export function Inspector({ event }: { event: EvidenceEvent | null }) {
  if (!event) {
    return (
      <aside className="flex h-full flex-col justify-between rounded-xl bg-bg-elevated p-5 shadow-[0_0_0_1px_color-mix(in_oklab,var(--color-fg)_10%,transparent)]">
        <div>
          <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-fg-subtle">
            Inspector
          </p>
          <h2 className="font-display mt-3 text-2xl leading-tight text-fg">
            Streams remain streams.
          </h2>
          <p className="mt-3 max-w-prose text-sm leading-relaxed text-fg-muted">
            Select a record. Physical measurements, texts, formations, and
            sensor clips are not interchangeable. Convergence is a question
            the atlas is allowed to ask — not an answer it is allowed to
            give.
          </p>
        </div>
        <ProtocolStrip compact />
      </aside>
    );
  }

  const meta = CLASS_META[event.class];
  const level = LEVEL_META[event.evidenceLevel];

  return (
    <aside className="flex h-full flex-col overflow-hidden rounded-xl bg-bg-elevated shadow-[0_0_0_1px_color-mix(in_oklab,var(--color-fg)_10%,transparent)]">
      <div className="flex-1 overflow-y-auto p-5">
        <div className="flex items-center justify-between gap-3">
          <ClassMark cls={event.class} />
          <span className="font-mono text-[10px] uppercase tracking-[0.14em] text-fg-subtle">
            {level.label} · {event.spatial}
          </span>
        </div>
        <h2 className="font-display mt-3 text-[1.65rem] leading-tight text-fg">
          {event.title}
        </h2>
        <p className="mt-2 font-mono text-xs tabular text-fg-muted">
          {formatSpan(event.yearStart, event.yearEnd)}
          {event.yearStart < 0
            ? ` · ${Math.round(yearToBp((event.yearStart + event.yearEnd) / 2)).toLocaleString("en-US")} BP`
            : null}
          {event.datingSigmaYears
            ? ` · σ ${event.datingSigmaYears} yr`
            : null}
        </p>
        <p className="mt-1 text-sm text-fg-muted">{event.locationLabel}</p>

        <p className="mt-4 text-sm leading-relaxed text-fg">{event.summary}</p>

        <section className="mt-5 rounded-md bg-bg p-3">
          <h3 className="font-mono text-[10px] uppercase tracking-[0.16em] text-fg-subtle">
            Measured
          </h3>
          <p className="mt-1.5 text-sm leading-relaxed text-fg">{event.measured}</p>
        </section>

        <section className="mt-3 rounded-md bg-bg p-3">
          <h3 className="font-mono text-[10px] uppercase tracking-[0.16em] text-fg-subtle">
            Not equivalent to
          </h3>
          <p className="mt-1.5 text-sm leading-relaxed text-fg-muted">
            {event.notEquivalentTo}
          </p>
        </section>

        <p className="mt-4 text-xs leading-relaxed text-fg-subtle">{meta.kind}</p>
        <p className="mt-1 text-xs leading-relaxed text-fg-subtle">{level.meaning}</p>

        <ul className="mt-4 space-y-1.5">
          {event.sources.map((s) => (
            <li key={s.label} className="text-xs leading-snug text-fg-muted">
              {s.url ? (
                <a
                  href={s.url}
                  target="_blank"
                  rel="noreferrer"
                  className="underline decoration-border-strong underline-offset-2 hover:text-fg"
                >
                  {s.label}
                </a>
              ) : (
                s.label
              )}
              {s.year ? <span className="tabular"> ({s.year})</span> : null}
            </li>
          ))}
        </ul>
      </div>
      <div className="border-t border-border px-5 py-3">
        <p className="font-mono text-[10px] uppercase tracking-[0.16em] text-fg-subtle">
          Receipt
        </p>
        <p className="mt-1 break-all font-mono text-[11px] text-fg-muted">
          {event.receipt}
        </p>
      </div>
    </aside>
  );
}
