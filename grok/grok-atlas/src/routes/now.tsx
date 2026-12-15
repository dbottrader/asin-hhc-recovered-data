import { createFileRoute, Link } from "@tanstack/react-router";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Shell } from "@/components/shell";
import { SOLAR_YEARLY, SPACE_WEATHER } from "@/lib/data/solar";
import { EVENTS_BY_ID } from "@/lib/data/events";
import { cn } from "@/lib/utils";

export const Route = createFileRoute("/now")({ component: NowPage });

function NowPage() {
  const recent = SOLAR_YEARLY.filter((d) => d.year >= 1990);

  return (
    <Shell>
      <header className="max-w-2xl">
        <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-fg-subtle">
          Contemporary desk · solar state as background
        </p>
        <h1 className="font-display mt-1 text-3xl text-fg sm:text-4xl">Now</h1>
        <p className="mt-2 text-sm leading-relaxed text-fg-muted">
          The hypothesis is not “flare, therefore lights.” It is whether the
          evolving solar-geophysical state has any measurable relationship to
          when or how anomalous observations appear — after sky controls, and
          against nights when nothing was claimed.
        </p>
      </header>

      <section className="mt-6 rounded-xl bg-bg-elevated p-4 shadow-[0_0_0_1px_color-mix(in_oklab,var(--color-fg)_10%,transparent)] sm:p-5">
        <p className="font-mono text-[10px] uppercase tracking-[0.16em] text-fg-subtle">
          Sunspot number · 1990–2026
        </p>
        <div className="mt-3 h-56 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={recent} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
              <CartesianGrid stroke="var(--color-border)" vertical={false} />
              <XAxis
                dataKey="year"
                tick={{ fill: "var(--color-fg-subtle)", fontSize: 11 }}
                axisLine={{ stroke: "var(--color-border)" }}
                tickLine={false}
              />
              <YAxis
                tick={{ fill: "var(--color-fg-subtle)", fontSize: 11 }}
                axisLine={false}
                tickLine={false}
                width={36}
              />
              <Tooltip
                contentStyle={{
                  background: "var(--color-bg)",
                  border: "1px solid var(--color-border)",
                  borderRadius: 8,
                  color: "var(--color-fg)",
                  fontSize: 12,
                }}
              />
              <Area
                type="monotone"
                dataKey="ssn"
                stroke="var(--color-stream-solar)"
                fill="color-mix(in oklab, var(--color-stream-solar) 28%, transparent)"
                strokeWidth={1.6}
                name="SSN"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
        <p className="mt-2 text-xs text-fg-subtle">
          Cycle 25 is high because it is a peak. Using a peak year as “evidence”
          for a specific sighting is a category error.
        </p>
      </section>

      <div className="mt-6 overflow-x-auto rounded-xl bg-bg-elevated shadow-[0_0_0_1px_color-mix(in_oklab,var(--color-fg)_10%,transparent)]">
        <table className="w-full min-w-[720px] text-left text-sm">
          <thead>
            <tr className="border-b border-border font-mono text-[10px] uppercase tracking-[0.14em] text-fg-subtle">
              <th className="px-4 py-3 font-medium">Date</th>
              <th className="px-3 py-3 font-medium">Kind</th>
              <th className="px-3 py-3 font-medium">SSN</th>
              <th className="px-3 py-3 font-medium">GOES / CME</th>
              <th className="px-3 py-3 font-medium">Wind / Bz / Kp</th>
              <th className="px-3 py-3 font-medium">Sky</th>
            </tr>
          </thead>
          <tbody>
            {SPACE_WEATHER.map((row) => {
              const ev = row.eventId ? EVENTS_BY_ID[row.eventId] : null;
              return (
                <tr key={row.id} className="border-b border-border last:border-0">
                  <td className="px-4 py-3 align-top">
                    <p className="tabular text-fg">{row.date}</p>
                    <p className="mt-1 text-xs text-fg-muted">
                      {ev ? ev.title : "Control date"}
                    </p>
                  </td>
                  <td className="px-3 py-3 align-top">
                    <span
                      className={cn(
                        "font-mono text-[10px] uppercase tracking-[0.14em]",
                        row.kind === "control" ? "text-candidate" : "text-hold",
                      )}
                    >
                      {row.kind}
                    </span>
                  </td>
                  <td className="px-3 py-3 align-top tabular text-fg">{row.ssn}</td>
                  <td className="px-3 py-3 align-top text-fg-muted">
                    {row.goes}
                    <span className="block text-xs">{row.cme}</span>
                  </td>
                  <td className="px-3 py-3 align-top tabular text-fg-muted">
                    {row.wind} km/s · Bz {row.bz} · Kp {row.kp}
                    <span className="block text-xs">{row.protons}</span>
                  </td>
                  <td className="px-3 py-3 align-top text-fg-muted">{row.moon}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <ul className="mt-3 space-y-2">
        {SPACE_WEATHER.map((row) => (
          <li key={`${row.id}-n`} className="text-xs leading-relaxed text-fg-subtle">
            <span className="font-mono text-fg-muted">{row.date}.</span> {row.note}
          </li>
        ))}
      </ul>

      <section className="mt-8 grid gap-3 md:grid-cols-3">
        {[
          {
            t: "May 2024 G5 storm",
            d: "A real extreme. In this atlas it is a control date, not a UAP case.",
          },
          {
            t: "Tehran 20 Sep 2026",
            d: "No major flare/CME lock. Moonlit cloud deck is the nearer fact. Provenance still incomplete.",
          },
          {
            t: "PR135 swarm",
            d: "Lives in a peak year. That is background rate, not identification. Open the case file.",
          },
        ].map((card) => (
          <div key={card.t} className="rounded-xl bg-bg-elevated p-4">
            <h2 className="text-sm text-fg">{card.t}</h2>
            <p className="mt-2 text-sm leading-relaxed text-fg-muted">{card.d}</p>
          </div>
        ))}
      </section>

      <p className="mt-6 text-sm text-fg-muted">
        Continue in{" "}
        <Link to="/cases/$id" params={{ id: "solar-uap" }} className="text-fg underline underline-offset-2">
          the solar × anomaly case
        </Link>{" "}
        or{" "}
        <Link to="/cases/$id" params={{ id: "pr135" }} className="text-fg underline underline-offset-2">
          PR135
        </Link>
        .
      </p>
    </Shell>
  );
}
