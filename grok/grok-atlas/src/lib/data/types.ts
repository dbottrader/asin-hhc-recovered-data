export const EVIDENCE_CLASSES = [
  "solar",
  "geomagnetic",
  "climate",
  "isotope",
  "archaeology",
  "astronomical",
  "textual",
  "observational",
  "formation",
] as const;

export type EvidenceClass = (typeof EVIDENCE_CLASSES)[number];

export type EvidenceLevel = 0 | 1 | 2 | 3 | 4 | 5;

export type SpatialScope = "global" | "regional" | "local" | "unknown";

export type SourceRef = {
  label: string;
  year?: number;
  url?: string;
};

export type EvidenceEvent = {
  id: string;
  title: string;
  class: EvidenceClass;
  yearStart: number;
  yearEnd: number;
  datingSigmaYears: number;
  spatial: SpatialScope;
  lat: number | null;
  lon: number | null;
  locationLabel: string;
  summary: string;
  measured: string;
  notEquivalentTo: string;
  sources: SourceRef[];
  evidenceLevel: EvidenceLevel;
  tags: string[];
  receipt: string;
};

export type TimeFrame = {
  id: string;
  label: string;
  start: number;
  end: number;
  blurb: string;
};

export type HypothesisStatus = "live" | "weakened" | "favored" | "identified";

export type CaseFile = {
  id: string;
  title: string;
  subtitle: string;
  yearLabel: string;
  status: "open" | "weakened" | "candidate" | "identified";
  relatedEventIds: string[];
  hypotheses: { id: string; label: string; status: HypothesisStatus; note: string }[];
  inventory: string[];
  missing: string[];
  reading: string;
};

export type Convergence = {
  id: string;
  label: string;
  yearStart: number;
  yearEnd: number;
  eventIds: string[];
  classes: EvidenceClass[];
  score: number;
  geoBonus: boolean;
  meanSigma: number;
  status: "adjacency" | "candidate" | "strong-candidate";
  caution: string;
};

export const CLASS_META: Record<
  EvidenceClass,
  { label: string; short: string; kind: string; token: string }
> = {
  solar: {
    label: "Solar",
    short: "SOL",
    kind: "Physical measurement / reconstruction",
    token: "var(--color-stream-solar)",
  },
  geomagnetic: {
    label: "Geomagnetic",
    short: "GEO",
    kind: "Physical measurement / reconstruction",
    token: "var(--color-stream-geomagnetic)",
  },
  climate: {
    label: "Paleoclimate",
    short: "CLM",
    kind: "Physical proxy",
    token: "var(--color-stream-climate)",
  },
  isotope: {
    label: "Cosmogenic isotope",
    short: "ISO",
    kind: "Physical measurement",
    token: "var(--color-stream-isotope)",
  },
  archaeology: {
    label: "Archaeology",
    short: "ARC",
    kind: "Material / settlement record",
    token: "var(--color-stream-archaeology)",
  },
  astronomical: {
    label: "Ancient astronomy",
    short: "AST",
    kind: "Dated observational record",
    token: "var(--color-stream-astronomical)",
  },
  textual: {
    label: "Textual tradition",
    short: "TXT",
    kind: "Text — not a measurement",
    token: "var(--color-stream-textual)",
  },
  observational: {
    label: "Modern observation",
    short: "OBS",
    kind: "Sensor or witness record",
    token: "var(--color-stream-observational)",
  },
  formation: {
    label: "Observed formation",
    short: "FRM",
    kind: "Documented pattern on the ground",
    token: "var(--color-stream-formation)",
  },
};

export const LEVEL_META: Record<EvidenceLevel, { label: string; meaning: string }> = {
  0: { label: "E0", meaning: "Anecdote. No receipt." },
  1: { label: "E1", meaning: "Single-source observation." },
  2: { label: "E2", meaning: "Documented with provenance." },
  3: { label: "E3", meaning: "Independently corroborated within class." },
  4: { label: "E4", meaning: "Multi-class temporal adjacency." },
  5: { label: "E5", meaning: "Multi-class, geographic, survives controls." },
};
