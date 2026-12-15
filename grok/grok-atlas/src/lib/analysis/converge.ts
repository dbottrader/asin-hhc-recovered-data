import { expandedInterval } from "@/lib/analysis/receipts";
import type {
  Convergence,
  EvidenceClass,
  EvidenceEvent,
} from "@/lib/data/types";

export type ConvergeOptions = {
  start: number;
  end: number;
  sigmaK: number;
  minClasses: number;
  enabled: EvidenceClass[];
  requireGeo: boolean;
};

const PHYSICAL: EvidenceClass[] = [
  "solar",
  "geomagnetic",
  "climate",
  "isotope",
];

function haversineKm(
  a: { lat: number; lon: number },
  b: { lat: number; lon: number },
): number {
  const R = 6371;
  const dLat = ((b.lat - a.lat) * Math.PI) / 180;
  const dLon = ((b.lon - a.lon) * Math.PI) / 180;
  const la1 = (a.lat * Math.PI) / 180;
  const la2 = (b.lat * Math.PI) / 180;
  const h =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(la1) * Math.cos(la2) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.min(1, Math.sqrt(h)));
}

function overlaps(a: [number, number], b: [number, number]): boolean {
  return a[0] <= b[1] && b[0] <= a[1];
}

function union(a: [number, number], b: [number, number]): [number, number] {
  return [Math.min(a[0], b[0]), Math.max(a[1], b[1])];
}

function clusterEvents(
  events: EvidenceEvent[],
  k: number,
): EvidenceEvent[][] {
  const items = events.map((e) => ({
    e,
    iv: expandedInterval(e.yearStart, e.yearEnd, e.datingSigmaYears, k),
  }));
  items.sort((a, b) => a.iv[0] - b.iv[0]);

  const clusters: { members: EvidenceEvent[]; iv: [number, number] }[] = [];
  for (const item of items) {
    const last = clusters[clusters.length - 1];
    if (last && overlaps(last.iv, item.iv)) {
      last.members.push(item.e);
      last.iv = union(last.iv, item.iv);
    } else {
      clusters.push({ members: [item.e], iv: item.iv });
    }
  }
  return clusters.map((c) => c.members);
}

function geoBonus(members: EvidenceEvent[]): boolean {
  const pts = members.filter(
    (m): m is EvidenceEvent & { lat: number; lon: number } =>
      m.lat !== null && m.lon !== null,
  );
  if (pts.length < 2) return false;
  for (let i = 0; i < pts.length; i++) {
    for (let j = i + 1; j < pts.length; j++) {
      if (haversineKm(pts[i], pts[j]) <= 1600) return true;
    }
  }
  return false;
}

function scoreOf(members: EvidenceEvent[], classes: EvidenceClass[]): number {
  const meanSigma =
    members.reduce((s, m) => s + m.datingSigmaYears, 0) / members.length;
  const tightness = 1 / (1 + meanSigma / 80);
  const span =
    Math.max(...members.map((m) => m.yearEnd)) -
    Math.min(...members.map((m) => m.yearStart));
  const spanTerm = 1 / (1 + Math.max(0, span) / 40);
  const mix =
    members.some((m) => PHYSICAL.includes(m.class)) &&
    members.some((m) => !PHYSICAL.includes(m.class))
      ? 0.15
      : 0;
  const g = geoBonus(members) ? 0.2 : 0;
  return Number(
    (classes.length * 1.15 + tightness + spanTerm + mix + g).toFixed(2),
  );
}

function cautionFor(members: EvidenceEvent[], classes: EvidenceClass[]): string {
  const hasText = classes.includes("textual");
  const hasPhys = classes.some((c) => PHYSICAL.includes(c));
  const hasForm = classes.includes("formation");
  const wide = members.some((m) => m.datingSigmaYears >= 50);
  const parts: string[] = [];
  if (hasText && hasPhys) {
    parts.push(
      "A textual tradition is not a measurement. Adjacency is not authorship of cause.",
    );
  }
  if (hasForm) {
    parts.push(
      "An observed formation is not evidence for any proposed meaning of that formation.",
    );
  }
  if (wide) {
    parts.push("At least one member has dating uncertainty ≥ 50 years.");
  }
  if (classes.length < 3) {
    parts.push("Two-class overlap is adjacency, not a candidate.");
  }
  if (!parts.length) {
    parts.push(
      "Survives as a candidate only. Controls, alternatives, and independent reproduction still apply.",
    );
  }
  return parts.join(" ");
}

function statusOf(
  n: number,
  score: number,
): Convergence["status"] {
  if (n >= 4 && score >= 6) return "strong-candidate";
  if (n >= 3) return "candidate";
  return "adjacency";
}

export function detectConvergences(
  events: EvidenceEvent[],
  opt: ConvergeOptions,
): Convergence[] {
  const pool = events.filter(
    (e) =>
      opt.enabled.includes(e.class) &&
      e.yearEnd >= opt.start &&
      e.yearStart <= opt.end,
  );
  const clusters = clusterEvents(pool, opt.sigmaK);
  const out: Convergence[] = [];

  clusters.forEach((members, i) => {
    const classes = [...new Set(members.map((m) => m.class))];
    if (classes.length < opt.minClasses) return;
    if (opt.requireGeo && !geoBonus(members)) return;
    const yearStart = Math.min(...members.map((m) => m.yearStart));
    const yearEnd = Math.max(...members.map((m) => m.yearEnd));
    const meanSigma =
      members.reduce((s, m) => s + m.datingSigmaYears, 0) / members.length;
    const score = scoreOf(members, classes);
    out.push({
      id: `cv-${opt.start}-${opt.end}-${i}-${members.map((m) => m.id).join(".")}`,
      label: labelFor(members, classes, yearStart, yearEnd),
      yearStart,
      yearEnd,
      eventIds: members.map((m) => m.id),
      classes,
      score,
      geoBonus: geoBonus(members),
      meanSigma: Number(meanSigma.toFixed(1)),
      status: statusOf(classes.length, score),
      caution: cautionFor(members, classes),
    });
  });

  return out.sort((a, b) => b.score - a.score);
}

function labelFor(
  members: EvidenceEvent[],
  classes: EvidenceClass[],
  start: number,
  end: number,
): string {
  const titles = members
    .slice()
    .sort((a, b) => a.yearStart - b.yearStart)
    .slice(0, 2)
    .map((m) => m.title);
  const span =
    Math.abs(start - end) < 2
      ? `${Math.round((start + end) / 2)}`
      : `${Math.round(start)}–${Math.round(end)}`;
  return `${span} · ${classes.length} classes · ${titles[0] ?? "cluster"}`;
}

function mulberry32(seed: number) {
  let a = seed >>> 0;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export type NullResult = {
  observed: number;
  mean: number;
  pGreaterOrEqual: number;
  trials: number;
};

export function nullModel(
  events: EvidenceEvent[],
  opt: ConvergeOptions,
  trials = 180,
  seed = 7,
): NullResult {
  const observed = detectConvergences(events, opt).length;
  const pool = events.filter(
    (e) =>
      opt.enabled.includes(e.class) &&
      e.yearEnd >= opt.start &&
      e.yearStart <= opt.end,
  );
  const rng = mulberry32(seed);
  let ge = 0;
  let sum = 0;
  const range = Math.max(1, opt.end - opt.start);

  for (let t = 0; t < trials; t++) {
    const shuffled = pool.map((e) => {
      const dur = Math.max(0, e.yearEnd - e.yearStart);
      const mid = opt.start + rng() * range;
      return {
        ...e,
        yearStart: mid - dur / 2,
        yearEnd: mid + dur / 2,
      };
    });
    const n = detectConvergences(shuffled, opt).length;
    sum += n;
    if (n >= observed) ge += 1;
  }

  return {
    observed,
    mean: Number((sum / trials).toFixed(2)),
    pGreaterOrEqual: Number((ge / trials).toFixed(3)),
    trials,
  };
}
