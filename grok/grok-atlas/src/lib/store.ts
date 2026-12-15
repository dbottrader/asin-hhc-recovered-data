import { create } from "zustand";
import { EVENTS } from "@/lib/data/events";
import { FRAMES } from "@/lib/data/frames";
import {
  EVIDENCE_CLASSES,
  type EvidenceClass,
  type EvidenceEvent,
  type TimeFrame,
} from "@/lib/data/types";

export type AtlasState = {
  frameId: string;
  enabled: Record<EvidenceClass, boolean>;
  selectedId: string | null;
  convergeId: string | null;
  sigmaK: number;
  minClasses: number;
  requireGeo: boolean;
  query: string;
  setFrame: (id: string) => void;
  toggleClass: (c: EvidenceClass) => void;
  setAllClasses: (on: boolean) => void;
  select: (id: string | null) => void;
  setConverge: (id: string | null) => void;
  setSigmaK: (n: number) => void;
  setMinClasses: (n: number) => void;
  setRequireGeo: (v: boolean) => void;
  setQuery: (q: string) => void;
};

const allOn = Object.fromEntries(
  EVIDENCE_CLASSES.map((c) => [c, true]),
) as Record<EvidenceClass, boolean>;

export const useAtlas = create<AtlasState>((set) => ({
  frameId: "now",
  enabled: allOn,
  selectedId: null,
  convergeId: null,
  sigmaK: 1,
  minClasses: 2,
  requireGeo: false,
  query: "",
  setFrame: (id) =>
    set({ frameId: id, selectedId: null, convergeId: null }),
  toggleClass: (c) =>
    set((s) => ({ enabled: { ...s.enabled, [c]: !s.enabled[c] } })),
  setAllClasses: (on) =>
    set({
      enabled: Object.fromEntries(
        EVIDENCE_CLASSES.map((c) => [c, on]),
      ) as Record<EvidenceClass, boolean>,
    }),
  select: (id) => set({ selectedId: id, convergeId: null }),
  setConverge: (id) => set({ convergeId: id, selectedId: null }),
  setSigmaK: (n) => set({ sigmaK: n }),
  setMinClasses: (n) => set({ minClasses: n }),
  setRequireGeo: (v) => set({ requireGeo: v }),
  setQuery: (q) => set({ query: q }),
}));

export function frameById(id: string): TimeFrame {
  return FRAMES.find((f) => f.id === id) ?? FRAMES[0]!;
}

export function filterEvents(
  events: EvidenceEvent[],
  frame: TimeFrame,
  enabled: Record<EvidenceClass, boolean>,
  query: string,
): EvidenceEvent[] {
  const q = query.trim().toLowerCase();
  return events.filter((e) => {
    if (!enabled[e.class]) return false;
    if (e.yearEnd < frame.start || e.yearStart > frame.end) return false;
    if (!q) return true;
    return (
      e.title.toLowerCase().includes(q) ||
      e.summary.toLowerCase().includes(q) ||
      e.tags.some((t) => t.toLowerCase().includes(q)) ||
      e.locationLabel.toLowerCase().includes(q)
    );
  });
}
