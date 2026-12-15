import { createFileRoute, Link } from "@tanstack/react-router";
import { Shell } from "@/components/shell";
import { CASES_BY_ID } from "@/lib/data/cases";
import { EVENTS_BY_ID } from "@/lib/data/events";
import { CLASS_META } from "@/lib/data/types";
import { cn } from "@/lib/utils";
import { useAtlas } from "@/lib/store";

export const Route = createFileRoute("/cases/$id")({ component: CasePage });

const HSTATUS: Record<string, string> = {
  live: "text-hold",
  weakened: "text-weakened",
  favored: "text-candidate",
  identified: "text-survives",
};

function CasePage() {
  const { id } = Route.useParams();
  const file = CASES_BY_ID[id];
  const select = useAtlas((s) => s.select);

  if (!file) {
    return (
      <Shell>
        <p className="text-sm text-fg-muted">No case with that id.</p>
        <Link to="/cases" className="mt-3 inline-block text-sm text-fg underline">
          All cases
        </Link>
      </Shell>
    );
  }

  return (
    <Shell>
      <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-fg-subtle">
        <Link to="/cases" className="hover:text-fg">
          Cases
        </Link>
        <span> / {file.yearLabel}</span>
      </p>
      <div className="mt-2 flex flex-wrap items-end justify-between gap-3">
        <h1 className="font-display max-w-3xl text-3xl leading-tight text-fg sm:text-4xl">
          {file.title}
        </h1>
        <span className="font-mono text-[11px] uppercase tracking-[0.16em] text-fg-muted">
          {file.status}
        </span>
      </div>
      <p className="mt-3 max-w-2xl text-sm leading-relaxed text-fg-muted">
        {file.subtitle}
      </p>

      <p className="mt-8 max-w-2xl text-base leading-relaxed text-fg">{file.reading}</p>

      <h2 className="mt-10 font-mono text-[11px] uppercase tracking-[0.16em] text-fg-subtle">
        Competing models
      </h2>
      <ul className="mt-3 grid gap-3">
        {file.hypotheses.map((h) => (
          <li
            key={h.id}
            className="rounded-xl bg-bg-elevated p-4 shadow-[0_0_0_1px_color-mix(in_oklab,var(--color-fg)_10%,transparent)]"
          >
            <div className="flex items-center justify-between gap-3">
              <p className="text-sm text-fg">
                <span className="font-mono text-fg-subtle">{h.id} · </span>
                {h.label}
              </p>
              <span
                className={cn(
                  "font-mono text-[10px] uppercase tracking-[0.14em]",
                  HSTATUS[h.status],
                )}
              >
                {h.status}
              </span>
            </div>
            <p className="mt-2 text-sm leading-relaxed text-fg-muted">{h.note}</p>
          </li>
        ))}
      </ul>

      <div className="mt-8 grid gap-4 md:grid-cols-2">
        <section className="rounded-xl bg-bg-elevated p-4">
          <h3 className="font-mono text-[11px] uppercase tracking-[0.16em] text-fg-subtle">
            In the public file
          </h3>
          <ul className="mt-3 space-y-2">
            {file.inventory.map((row) => (
              <li key={row} className="text-sm text-fg">
                {row}
              </li>
            ))}
          </ul>
        </section>
        <section className="rounded-xl bg-bg-elevated p-4">
          <h3 className="font-mono text-[11px] uppercase tracking-[0.16em] text-fg-subtle">
            Missing · HOLD
          </h3>
          <ul className="mt-3 space-y-2">
            {file.missing.map((row) => (
              <li key={row} className="text-sm text-fg-muted">
                {row}
              </li>
            ))}
          </ul>
        </section>
      </div>

      <h2 className="mt-10 font-mono text-[11px] uppercase tracking-[0.16em] text-fg-subtle">
        Related records
      </h2>
      <ul className="mt-3 divide-y divide-border rounded-xl bg-bg-elevated">
        {file.relatedEventIds.map((eid) => {
          const e = EVENTS_BY_ID[eid];
          if (!e) return null;
          return (
            <li key={eid}>
              <Link
                to="/"
                onClick={() => select(eid)}
                className="flex items-start gap-3 px-4 py-3 hover:bg-bg-subtle"
              >
                <span
                  className="mt-1.5 size-2 shrink-0 rounded-full"
                  style={{ background: CLASS_META[e.class].token }}
                />
                <span>
                  <span className="block text-sm text-fg">{e.title}</span>
                  <span className="block text-xs text-fg-subtle">{CLASS_META[e.class].kind}</span>
                </span>
              </Link>
            </li>
          );
        })}
      </ul>
    </Shell>
  );
}
