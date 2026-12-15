import { createFileRoute, Link } from "@tanstack/react-router";
import { Shell } from "@/components/shell";
import { CASES } from "@/lib/data/cases";
import { cn } from "@/lib/utils";

export const Route = createFileRoute("/cases")({ component: CasesPage });

const STATUS: Record<string, string> = {
  open: "text-hold",
  candidate: "text-candidate",
  weakened: "text-weakened",
  identified: "text-survives",
};

function CasesPage() {
  return (
    <Shell>
      <header className="max-w-2xl">
        <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-fg-subtle">
          Competing models · missing inventory
        </p>
        <h1 className="font-display mt-1 text-3xl text-fg sm:text-4xl">Cases</h1>
        <p className="mt-2 text-sm leading-relaxed text-fg-muted">
          Each file keeps hypotheses live until evidence kills them. Status is
          a reading of the public record in this atlas, not a court finding.
        </p>
      </header>
      <ul className="mt-6 grid gap-3 sm:grid-cols-2">
        {CASES.map((c) => (
          <li key={c.id}>
            <Link
              to="/cases/$id"
              params={{ id: c.id }}
              className="block rounded-xl bg-bg-elevated p-5 shadow-[0_0_0_1px_color-mix(in_oklab,var(--color-fg)_10%,transparent)] transition-[box-shadow] duration-150 hover:shadow-[0_0_0_1px_color-mix(in_oklab,var(--color-fg)_22%,transparent)]"
            >
              <div className="flex items-center justify-between gap-3">
                <span className="font-mono text-[10px] uppercase tracking-[0.16em] text-fg-subtle">
                  {c.yearLabel}
                </span>
                <span
                  className={cn(
                    "font-mono text-[10px] uppercase tracking-[0.16em]",
                    STATUS[c.status],
                  )}
                >
                  {c.status}
                </span>
              </div>
              <h2 className="font-display mt-3 text-2xl leading-tight text-fg">
                {c.title}
              </h2>
              <p className="mt-2 text-sm leading-relaxed text-fg-muted">{c.subtitle}</p>
            </Link>
          </li>
        ))}
      </ul>
    </Shell>
  );
}
