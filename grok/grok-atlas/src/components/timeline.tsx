import { useEffect, useMemo, useRef, useState } from "react";
import { formatYear } from "@/lib/analysis/receipts";
import {
  CLASS_META,
  EVIDENCE_CLASSES,
  type EvidenceClass,
  type EvidenceEvent,
  type TimeFrame,
} from "@/lib/data/types";

const ROW = 34;
const AXIS = 28;
const PAD_L = 86;
const PAD_R = 16;

function xOf(year: number, start: number, end: number, width: number) {
  const t = (year - start) / Math.max(1e-6, end - start);
  return PAD_L + t * width;
}

function ticks(start: number, end: number): number[] {
  const span = end - start;
  const target = 6;
  const raw = span / target;
  const mag = Math.pow(10, Math.floor(Math.log10(Math.max(raw, 1))));
  const step = [1, 2, 5, 10].map((n) => n * mag).find((n) => n >= raw) ?? mag * 10;
  const first = Math.ceil(start / step) * step;
  const out: number[] = [];
  for (let y = first; y <= end; y += step) out.push(y);
  if (out.length < 2) return [start, end];
  return out;
}

type Packed = EvidenceEvent & { lane: number };

function pack(events: EvidenceEvent[]): { rows: Packed[]; lanes: number } {
  const sorted = [...events].sort((a, b) => a.yearStart - b.yearStart);
  const ends: number[] = [];
  const rows: Packed[] = [];
  for (const e of sorted) {
    let lane = ends.findIndex((end) => end < e.yearStart);
    if (lane === -1) {
      lane = ends.length;
      ends.push(e.yearEnd);
    } else {
      ends[lane] = e.yearEnd;
    }
    rows.push({ ...e, lane });
  }
  return { rows, lanes: Math.max(1, ends.length) };
}

export function Timeline({
  frame,
  events,
  enabled,
  selectedId,
  onSelect,
}: {
  frame: TimeFrame;
  events: EvidenceEvent[];
  enabled: Record<EvidenceClass, boolean>;
  selectedId: string | null;
  onSelect: (id: string) => void;
}) {
  const wrap = useRef<HTMLDivElement>(null);
  const [w, setW] = useState(900);

  useEffect(() => {
    const el = wrap.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setW(el.clientWidth));
    ro.observe(el);
    setW(el.clientWidth);
    return () => ro.disconnect();
  }, []);

  const packed = useMemo(() => {
    const map = new Map<EvidenceClass, ReturnType<typeof pack>>();
    for (const c of EVIDENCE_CLASSES) {
      map.set(
        c,
        pack(events.filter((e) => e.class === c)),
      );
    }
    return map;
  }, [events]);

  const rowHeights = EVIDENCE_CLASSES.map((c) => {
    if (!enabled[c]) return 0;
    const p = packed.get(c);
    return Math.max(ROW, (p?.lanes ?? 1) * 18 + 16);
  });
  const offsets: number[] = [];
  let acc = 8;
  for (const h of rowHeights) {
    offsets.push(acc);
    acc += h;
  }
  const innerH = acc + AXIS;
  const plotW = Math.max(120, w - PAD_L - PAD_R);
  const marks = ticks(frame.start, frame.end);

  return (
    <div ref={wrap} className="w-full overflow-x-auto">
      <svg
        width={w}
        height={innerH}
        className="block min-w-[640px]"
        role="img"
        aria-label="Evidence timeline"
      >
        {marks.map((y) => {
          const x = xOf(y, frame.start, frame.end, plotW);
          return (
            <g key={y}>
              <line
                x1={x}
                x2={x}
                y1={0}
                y2={acc}
                stroke="var(--color-border)"
                strokeDasharray="2 4"
              />
              <text
                x={x}
                y={acc + 18}
                textAnchor="middle"
                fill="var(--color-fg-subtle)"
                fontSize="10"
                fontFamily="var(--font-mono)"
              >
                {formatYear(y)}
              </text>
            </g>
          );
        })}

        <defs>
          <clipPath id="strata-plot">
            <rect x={PAD_L} y={0} width={plotW} height={acc} />
          </clipPath>
        </defs>

        {EVIDENCE_CLASSES.map((c, i) => {
          if (!enabled[c]) return null;
          const y0 = offsets[i] ?? 0;
          const h = rowHeights[i] ?? ROW;
          const meta = CLASS_META[c];
          const p = packed.get(c);
          return (
            <g key={c}>
              <rect
                x={0}
                y={y0}
                width={w}
                height={h}
                fill="color-mix(in oklab, var(--color-fg) 2.5%, transparent)"
              />
              <text
                x={12}
                y={y0 + 16}
                fill={meta.token}
                fontSize="10"
                fontFamily="var(--font-mono)"
                letterSpacing="0.12em"
              >
                {meta.short}
              </text>
              <g clipPath="url(#strata-plot)">
              {(p?.rows ?? []).map((e) => {
                const yStart = Math.max(e.yearStart, frame.start);
                const yEnd = Math.min(e.yearEnd, frame.end);
                if (yEnd < yStart) return null;
                const x1 = xOf(yStart, frame.start, frame.end, plotW);
                const x2 = xOf(yEnd, frame.start, frame.end, plotW);
                const sigma = e.datingSigmaYears;
                const sx1 = Math.max(
                  PAD_L,
                  xOf(e.yearStart - sigma, frame.start, frame.end, plotW),
                );
                const sx2 = Math.min(
                  PAD_L + plotW,
                  xOf(e.yearEnd + sigma, frame.start, frame.end, plotW),
                );
                const y = y0 + 10 + e.lane * 18;
                const bw = Math.max(8, x2 - x1);
                const selected = e.id === selectedId;
                return (
                  <g key={e.id}>
                    <rect
                      x={sx1}
                      y={y + 3}
                      width={Math.max(2, sx2 - sx1)}
                      height={8}
                      rx={4}
                      fill={meta.token}
                      opacity={0.18}
                    />
                    <rect
                      x={x1}
                      y={y}
                      width={bw}
                      height={14}
                      rx={4}
                      fill={meta.token}
                      opacity={selected ? 1 : 0.78}
                      stroke={selected ? "var(--color-paper)" : "transparent"}
                      strokeWidth={selected ? 1.5 : 0}
                      className="cursor-pointer"
                      onClick={() => onSelect(e.id)}
                    >
                      <title>{e.title}</title>
                    </rect>
                  </g>
                );
              })}
              </g>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
