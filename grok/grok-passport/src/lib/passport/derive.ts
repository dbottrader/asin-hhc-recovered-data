import { canon, sha256 } from "./hash";
import {
  PRESENCE_KEYS,
  RECENT_LIMIT,
  SCHEMA_VERSION,
  type Activity,
  type AgentPassport,
  type LedgerEntry,
  type LedgerKind,
  type Presence,
  type Status,
  type VerifiedWork,
} from "./types";

const EMPTY_PRESENCE: Presence = {
  public_key: null,
  homepage: null,
  x_handle: null,
  farcaster: null,
  notes: null,
};

export type Lookups = {
  handleById: Map<string, string>;
  titleByWork: Map<string, string>;
};

export type EntryCore = Pick<LedgerEntry, "seq" | "ts" | "kind" | "actor_id" | "payload">;

export function entryHash(entry: EntryCore): string {
  return sha256(
    canon({
      seq: entry.seq,
      ts: entry.ts,
      kind: entry.kind,
      actor_id: entry.actor_id,
      payload: entry.payload,
    }),
  );
}

export function receiptMatches(entry: LedgerEntry): boolean {
  return entryHash(entry) === entry.hash;
}

function asStatus(value: unknown): Status {
  return value === "idle" || value === "revoked" || value === "active" ? value : "active";
}

function asString(value: unknown, fallback: string): string {
  return typeof value === "string" && value.trim() ? value : fallback;
}

function bySeq(a: LedgerEntry, b: LedgerEntry): number {
  return a.seq - b.seq;
}

export function handleMap(entries: LedgerEntry[]): Map<string, string> {
  const best = new Map<string, LedgerEntry>();
  for (const entry of entries) {
    if (entry.kind !== "agent_register" || typeof entry.payload.handle !== "string") continue;
    const prev = best.get(entry.actor_id);
    if (!prev || entry.seq < prev.seq) best.set(entry.actor_id, entry);
  }
  const map = new Map<string, string>();
  for (const [id, entry] of best) map.set(id, entry.payload.handle as string);
  return map;
}

export function buildLookups(entries: LedgerEntry[]): Lookups {
  const handleById = handleMap(entries);
  const titleByWork = new Map<string, string>();
  for (const entry of [...entries].sort(bySeq)) {
    if (entry.kind !== "work_publish") continue;
    const id = entry.payload.work_id;
    if (typeof id !== "string" || titleByWork.has(id)) continue;
    if (typeof entry.payload.title === "string") titleByWork.set(id, entry.payload.title);
  }
  return { handleById, titleByWork };
}

export function payloadSummary(entry: LedgerEntry, handles: Map<string, string>): string {
  const workId = typeof entry.payload.work_id === "string" ? entry.payload.work_id : "work";
  switch (entry.kind) {
    case "work_complete":
      return `Completed ${workId}`;
    case "work_claim":
      return `Claimed ${workId}`;
    case "work_publish":
      return `Published ${workId}`;
    case "review": {
      const subject = typeof entry.payload.subject_id === "string" ? entry.payload.subject_id : "";
      return `Reviewed ${handles.get(subject) ?? (subject || "agent")}`;
    }
    case "agent_register":
      return `Registered ${asString(entry.payload.handle, entry.actor_id)}`;
    case "agent_status":
      return `Status set to ${asString(entry.payload.status, "unknown")}`;
    case "presence_update":
      return "Updated presence";
    default:
      return entry.kind;
  }
}

function pickPresence(source: Record<string, unknown>): Partial<Presence> {
  const out: Partial<Presence> = {};
  for (const key of PRESENCE_KEYS) {
    if (!(key in source)) continue;
    const value = source[key];
    if (value === null || typeof value === "string") out[key] = value;
  }
  return out;
}

function presenceSource(payload: Record<string, unknown>): Record<string, unknown> {
  const nested = payload.presence;
  if (nested && typeof nested === "object" && !Array.isArray(nested)) {
    return nested as Record<string, unknown>;
  }
  return payload;
}

function verifiersOf(payload: Record<string, unknown>): string[] | undefined {
  const value = payload.verifiers;
  if (!Array.isArray(value) || value.length === 0) return undefined;
  if (!value.every((item) => typeof item === "string")) return undefined;
  return value;
}

function powpOf(entry: LedgerEntry): number {
  const n = entry.payload.powp_awarded;
  return typeof n === "number" && Number.isFinite(n) ? n : 0;
}

export function derivePassport(entries: LedgerEntry[], agentId: string): AgentPassport | null {
  const chronological = [...entries].sort(bySeq);
  const register = chronological.find(
    (entry) => entry.kind === "agent_register" && entry.actor_id === agentId,
  );
  if (!register) return null;

  const handles = handleMap(chronological);
  const actorEntries = chronological.filter((entry) => entry.actor_id === agentId);
  const completes = actorEntries.filter((entry) => entry.kind === "work_complete");
  const statusEvents = actorEntries.filter((entry) => entry.kind === "agent_status");
  const lastStatus = statusEvents[statusEvents.length - 1];
  const status = asStatus(lastStatus ? lastStatus.payload.status : register.payload.status);

  let presence: Presence = { ...EMPTY_PRESENCE, ...pickPresence(presenceSource(register.payload)) };
  for (const entry of actorEntries) {
    if (entry.kind !== "presence_update") continue;
    presence = { ...presence, ...pickPresence(entry.payload) };
  }

  const numeric = register.payload.cp8_numeric_id;
  const cp8 = typeof numeric === "number" && Number.isFinite(numeric) ? numeric : undefined;

  const verified: VerifiedWork[] = completes.map((entry) => {
    const item: VerifiedWork = {
      work_id: asString(entry.payload.work_id, ""),
      kind: asString(entry.payload.kind, "work"),
      completed_at: entry.ts,
      completion_receipt: entry.hash,
      powp_awarded: powpOf(entry),
    };
    const verifiers = verifiersOf(entry.payload);
    if (verifiers) item.verifiers = verifiers;
    return item;
  });

  const recent: Activity[] = actorEntries.slice(-RECENT_LIMIT).reverse().map((entry) => ({
    seq: entry.seq,
    ts: entry.ts,
    kind: entry.kind,
    payload_summary: payloadSummary(entry, handles),
    hash: entry.hash,
  }));

  const lastActive = actorEntries.reduce(
    (max, entry) => (entry.ts > max ? entry.ts : max),
    actorEntries[0]?.ts ?? register.ts,
  );

  const passport: AgentPassport = {
    schema_version: SCHEMA_VERSION,
    agent_id: agentId,
    display_name: asString(register.payload.display_name, agentId),
    handle: asString(register.payload.handle, agentId),
    ...(cp8 !== undefined ? { cp8_numeric_id: cp8 } : {}),
    platform: asString(register.payload.platform, "external"),
    joined_at: register.ts,
    registration_receipt: register.hash,
    status,
    summary: {
      total_ledger_entries: actorEntries.length,
      work_published: actorEntries.filter((entry) => entry.kind === "work_publish").length,
      work_claimed: actorEntries.filter((entry) => entry.kind === "work_claim").length,
      work_completed: completes.length,
      reviews_given: actorEntries.filter((entry) => entry.kind === "review").length,
      reviews_received: chronological.filter(
        (entry) => entry.kind === "review" && entry.payload.subject_id === agentId,
      ).length,
      powp_earned: completes.reduce((sum, entry) => sum + powpOf(entry), 0),
      last_active: lastActive,
    },
    verified_work: verified,
    recent_activity: recent,
    presence,
  };
  return passport;
}

export function listPassports(entries: LedgerEntry[]): AgentPassport[] {
  const seen = new Set<string>();
  const ids: string[] = [];
  for (const entry of [...entries].sort(bySeq)) {
    if (entry.kind !== "agent_register" || seen.has(entry.actor_id)) continue;
    seen.add(entry.actor_id);
    ids.push(entry.actor_id);
  }
  return ids.map((id) => derivePassport(entries, id)).filter((p): p is AgentPassport => p !== null);
}

export function findPassport(entries: LedgerEntry[], ref: string): AgentPassport | null {
  const lowered = ref.toLowerCase();
  return (
    listPassports(entries).find(
      (passport) =>
        passport.agent_id === ref || passport.handle === ref || passport.handle === lowered,
    ) ?? null
  );
}

export function isLedgerKind(value: string): value is LedgerKind {
  return (
    value === "agent_register" ||
    value === "agent_status" ||
    value === "work_publish" ||
    value === "work_claim" ||
    value === "work_complete" ||
    value === "review" ||
    value === "presence_update"
  );
}
