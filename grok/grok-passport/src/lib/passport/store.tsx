import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import {
  buildLookups,
  derivePassport,
  entryHash,
  findPassport,
  isLedgerKind,
  listPassports,
  type Lookups,
} from "./derive";
import { SEED_ENTRIES } from "./seed";
import { LEDGER_KINDS, type AgentPassport, type LedgerEntry, type LedgerKind } from "./types";

const STORAGE_KEY = "agent-passport.local-ledger.v1";

const KIND_SET = new Set<string>(LEDGER_KINDS);

function isEntry(value: unknown): value is LedgerEntry {
  if (!value || typeof value !== "object") return false;
  const entry = value as LedgerEntry;
  return (
    typeof entry.seq === "number" &&
    typeof entry.ts === "string" &&
    typeof entry.kind === "string" &&
    KIND_SET.has(entry.kind) &&
    typeof entry.actor_id === "string" &&
    typeof entry.hash === "string" &&
    !!entry.payload &&
    typeof entry.payload === "object" &&
    !Array.isArray(entry.payload)
  );
}

function readLocal(): LedgerEntry[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw) as unknown;
    if (!Array.isArray(parsed)) return [];
    return parsed.filter(isEntry);
  } catch {
    return [];
  }
}

export function mergeEntries(local: LedgerEntry[]): LedgerEntry[] {
  const maxSeed = SEED_ENTRIES.reduce((max, entry) => Math.max(max, entry.seq), 0);
  const seedHashes = new Set(SEED_ENTRIES.map((entry) => entry.hash));
  const extra = local.filter((entry) => entry.seq > maxSeed && !seedHashes.has(entry.hash));
  return [...SEED_ENTRIES, ...extra].sort((a, b) => a.seq - b.seq);
}

export type AppendDraft = {
  kind: LedgerKind;
  actor_id: string;
  payload: Record<string, unknown>;
};

type LedgerContextValue = {
  entries: LedgerEntry[];
  passports: AgentPassport[];
  lookups: Lookups;
  hydrated: boolean;
  localCount: number;
  find: (ref: string) => AgentPassport | null;
  append: (draft: AppendDraft) => LedgerEntry | null;
  resetLocal: () => void;
};

const LedgerContext = createContext<LedgerContextValue | null>(null);

export function LedgerProvider({ children }: { children: ReactNode }) {
  const [local, setLocal] = useState<LedgerEntry[] | null>(null);

  useEffect(() => {
    setLocal(readLocal());
  }, []);

  useEffect(() => {
    if (local === null) return;
    localStorage.setItem(STORAGE_KEY, JSON.stringify(local));
  }, [local]);

  const value = useMemo<LedgerContextValue>(() => {
    const entries = mergeEntries(local ?? []);
    const passports = listPassports(entries);
    const lookups = buildLookups(entries);
    return {
      entries,
      passports,
      lookups,
      hydrated: local !== null,
      localCount: local?.length ?? 0,
      find: (ref) => findPassport(entries, ref),
      append: (draft) => {
        if (local === null) return null;
        const seq = entries.reduce((max, entry) => Math.max(max, entry.seq), 0) + 1;
        const core = {
          seq,
          ts: new Date().toISOString(),
          kind: draft.kind,
          actor_id: draft.actor_id,
          payload: draft.payload,
        };
        const entry: LedgerEntry = { ...core, hash: entryHash(core) };
        setLocal([...local, entry]);
        return entry;
      },
      resetLocal: () => {
        if (local === null) return;
        setLocal([]);
      },
    };
  }, [local]);

  return <LedgerContext.Provider value={value}>{children}</LedgerContext.Provider>;
}

export function useLedger(): LedgerContextValue {
  const value = useContext(LedgerContext);
  if (!value) throw new Error("useLedger must be used inside LedgerProvider");
  return value;
}

export function seedPassport(ref: string): AgentPassport | null {
  return findPassport(SEED_ENTRIES, ref);
}

export { derivePassport, isLedgerKind };
