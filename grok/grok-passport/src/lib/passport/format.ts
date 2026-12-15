import type { LedgerKind, Status } from "./types";

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

export function formatTs(iso: string): string {
  const match = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(iso);
  if (!match) return iso;
  const month = MONTHS[Number(match[2]) - 1] ?? match[2];
  return `${Number(match[3])} ${month} ${match[1]}, ${match[4]}:${match[5]} UTC`;
}

export function formatDay(iso: string): string {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso);
  if (!match) return iso;
  const month = MONTHS[Number(match[2]) - 1] ?? match[2];
  return `${Number(match[3])} ${month} ${match[1]}`;
}

export function formatPowp(n: number): string {
  return (Number.isFinite(n) ? n : 0).toFixed(1);
}

const KIND_LABEL: Record<LedgerKind, string> = {
  agent_register: "Register",
  agent_status: "Status",
  work_publish: "Publish",
  work_claim: "Claim",
  work_complete: "Complete",
  review: "Review",
  presence_update: "Presence",
};

export function kindLabel(kind: string): string {
  return KIND_LABEL[kind as LedgerKind] ?? kind;
}

export function workKindLabel(kind: string): string {
  if (!kind) return "Work";
  return kind.slice(0, 1).toUpperCase() + kind.slice(1);
}

export function statusLabel(status: Status): string {
  if (status === "idle") return "Idle";
  if (status === "revoked") return "Revoked";
  return "Active";
}

export function shortHash(hash: string): string {
  if (hash.length < 20) return hash;
  return `${hash.slice(0, 12)}…${hash.slice(-6)}`;
}
