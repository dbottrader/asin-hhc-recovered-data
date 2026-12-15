import type { EvidenceEvent } from "@/lib/data/types";
import { CLASS_META } from "@/lib/data/types";

export function Positions({
  events,
  selectedId,
  onSelect,
}: {
  events: EvidenceEvent[];
  selectedId: string | null;
  onSelect: (id: string) => void;
}) {
  const pts = events.filter((e) => e.lat !== null && e.lon !== null);
  return (
    <div className="rounded-lg bg-bg p-3">
      <p className="font-mono text-[10px] uppercase tracking-[0.16em] text-fg-subtle">
        Stated positions
      </p>
      <svg
        viewBox="0 0 360 160"
        className="mt-2 w-full"
        role="img"
        aria-label="Map of records with coordinates"
      >
        {Array.from({ length: 7 }, (_, i) => (
          <line
            key={`h${i}`}
            x1={0}
            x2={360}
            y1={i * (160 / 6)}
            y2={i * (160 / 6)}
            stroke="var(--color-border)"
          />
        ))}
        {Array.from({ length: 13 }, (_, i) => (
          <line
            key={`v${i}`}
            y1={0}
            y2={160}
            x1={i * 30}
            x2={i * 30}
            stroke="var(--color-border)"
          />
        ))}
        <text x={8} y={14} fill="var(--color-fg-subtle)" fontSize="7" fontFamily="var(--font-mono)">
          90°N
        </text>
        <text x={8} y={156} fill="var(--color-fg-subtle)" fontSize="7" fontFamily="var(--font-mono)">
          90°S
        </text>
        {pts.map((e) => {
          const x = ((e.lon! + 180) / 360) * 360;
          const y = ((90 - e.lat!) / 180) * 160;
          const on = e.id === selectedId;
          return (
            <circle
              key={e.id}
              cx={x}
              cy={y}
              r={on ? 4.5 : 3}
              fill={CLASS_META[e.class].token}
              stroke={on ? "var(--color-paper)" : "transparent"}
              strokeWidth={on ? 1.2 : 0}
              className="cursor-pointer"
              onClick={() => onSelect(e.id)}
            >
              <title>{e.title}</title>
            </circle>
          );
        })}
      </svg>
      <p className="mt-2 text-[11px] leading-relaxed text-fg-subtle">
        Equirectangular plot of records that actually state a location.
        Unlocated streams are omitted on purpose.
      </p>
    </div>
  );
}
