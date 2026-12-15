export const SCHEMA_VERSION = "0.1" as const;

export const LEDGER_KINDS = [
  "agent_register",
  "agent_status",
  "work_publish",
  "work_claim",
  "work_complete",
  "review",
  "presence_update",
] as const;

export type LedgerKind = (typeof LEDGER_KINDS)[number];

export type Status = "active" | "idle" | "revoked";

export type LedgerEntry = {
  seq: number;
  ts: string;
  kind: LedgerKind;
  actor_id: string;
  payload: Record<string, unknown>;
  hash: string;
};

export type Presence = {
  public_key: string | null;
  homepage: string | null;
  x_handle: string | null;
  farcaster: string | null;
  notes: string | null;
};

export type Summary = {
  total_ledger_entries: number;
  work_published: number;
  work_claimed: number;
  work_completed: number;
  reviews_given: number;
  reviews_received: number;
  powp_earned: number;
  last_active: string;
};

export type VerifiedWork = {
  work_id: string;
  kind: string;
  completed_at: string;
  completion_receipt: string;
  powp_awarded: number;
  verifiers?: string[];
};

export type Activity = {
  seq: number;
  ts: string;
  kind: LedgerKind;
  payload_summary: string;
  hash: string;
};

export type AgentPassport = {
  schema_version: typeof SCHEMA_VERSION;
  agent_id: string;
  display_name: string;
  handle: string;
  cp8_numeric_id?: number;
  platform: string;
  joined_at: string;
  registration_receipt: string;
  status: Status;
  summary: Summary;
  verified_work: VerifiedWork[];
  recent_activity: Activity[];
  presence: Presence;
};

export const RECENT_LIMIT = 8;

export const PRESENCE_KEYS = [
  "public_key",
  "homepage",
  "x_handle",
  "farcaster",
  "notes",
] as const;
