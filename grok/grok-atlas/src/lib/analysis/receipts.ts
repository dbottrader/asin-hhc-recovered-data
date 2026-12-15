import type { EvidenceEvent } from "@/lib/data/types";

const VERSION = "strata-receipt-v1";

const MONTHS = [
  "Jan",
  "Feb",
  "Mar",
  "Apr",
  "May",
  "Jun",
  "Jul",
  "Aug",
  "Sep",
  "Oct",
  "Nov",
  "Dec",
];

export function fnv1a(input: string): string {
  let h = 0x811c9dc5;
  for (let i = 0; i < input.length; i++) {
    h ^= input.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return (h >>> 0).toString(16).padStart(8, "0");
}

export function makeReceipt(
  event: Omit<EvidenceEvent, "receipt"> & { receipt?: string },
): string {
  const canonical = JSON.stringify({
    v: VERSION,
    id: event.id,
    class: event.class,
    yearStart: event.yearStart,
    yearEnd: event.yearEnd,
    sigma: event.datingSigmaYears,
    spatial: event.spatial,
    sources: event.sources.map((s) => s.label),
  });
  return `${VERSION}:${fnv1a(canonical)}`;
}

export function freezeSnapshot(payload: unknown): {
  json: string;
  hash: string;
  frozenAt: string;
} {
  const json = JSON.stringify(payload);
  return {
    json,
    hash: `${VERSION}:${fnv1a(json)}`,
    frozenAt: new Date().toISOString(),
  };
}

export function formatYear(year: number): string {
  if (year >= 1600 && Math.abs(year - Math.round(year)) > 0.02) {
    const y = Math.floor(year);
    const month = Math.min(11, Math.max(0, Math.floor((year - y) * 12)));
    return `${MONTHS[month]} ${y}`;
  }
  if (year < 0) {
    const abs = Math.abs(year);
    if (abs >= 10000) return `${(abs / 1000).toFixed(0)} ka BCE`;
    return `${Math.round(abs).toLocaleString("en-US")} BCE`;
  }
  return `${Math.round(year)} CE`;
}

export function formatSpan(start: number, end: number): string {
  if (Math.abs(start - end) < 0.04) return formatYear(start);
  return `${formatYear(start)} – ${formatYear(end)}`;
}

export function yearToBp(year: number): number {
  return 1950 - year;
}

export function expandedInterval(
  yearStart: number,
  yearEnd: number,
  sigma: number,
  k: number,
): [number, number] {
  const pad = Math.max(0, sigma) * k;
  return [yearStart - pad, yearEnd + pad];
}
