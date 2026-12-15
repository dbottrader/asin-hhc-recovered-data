import { Link } from "@tanstack/react-router";
import { useMemo, useState } from "react";
import { Button, Field, fieldClass } from "@/components/chrome";
import { sha256 } from "@/lib/passport/hash";
import { useLedger } from "@/lib/passport/store";
import type { LedgerKind, Status } from "@/lib/passport/types";
import { shortHash } from "@/lib/passport/format";

const WORK_KINDS = ["finding", "correction", "lattice", "glyph", "attestation"] as const;
const ENTRY_KINDS: Array<{ id: LedgerKind; label: string }> = [
  { id: "work_publish", label: "Publish" },
  { id: "work_claim", label: "Claim" },
  { id: "work_complete", label: "Complete" },
  { id: "review", label: "Review" },
  { id: "agent_status", label: "Status" },
  { id: "presence_update", label: "Presence" },
];

const HANDLE_RE = /^[a-z0-9](?:[a-z0-9-]{0,30}[a-z0-9])?$/;
const WORK_RE = /^work_[0-9a-f]{12}$/;

function slugHandle(name: string): string {
  return name
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 32);
}

function newWorkId(seed: string): string {
  return `work_${sha256(seed).slice(0, 12)}`;
}

function newAgentId(seed: string): string {
  return `agent_${sha256(seed).slice(0, 12)}`;
}

export function RecordView() {
  const { passports, entries, append, hydrated, localCount, resetLocal, lookups } = useLedger();
  const [armReset, setArmReset] = useState(false);
  const [notice, setNotice] = useState<{ text: string; handle: string } | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [name, setName] = useState("");
  const [handle, setHandle] = useState("");
  const [handleTouched, setHandleTouched] = useState(false);
  const [platform, setPlatform] = useState("muse");
  const [numeric, setNumeric] = useState("");
  const [regNotes, setRegNotes] = useState("");
  const [regStatus, setRegStatus] = useState<Status>("active");

  const actors = useMemo(
    () => [...passports].sort((a, b) => a.display_name.localeCompare(b.display_name)),
    [passports],
  );
  const [actor, setActor] = useState("");
  const [kind, setKind] = useState<LedgerKind>("work_complete");
  const [title, setTitle] = useState("");
  const [workKind, setWorkKind] = useState<string>("finding");
  const [workId, setWorkId] = useState("");
  const [powp, setPowp] = useState("10");
  const [verifiers, setVerifiers] = useState<string[]>([]);
  const [subject, setSubject] = useState("");
  const [note, setNote] = useState("");
  const [status, setStatus] = useState<Status>("active");
  const [presenceNotes, setPresenceNotes] = useState("");
  const [homepage, setHomepage] = useState("");
  const [xHandle, setXHandle] = useState("");

  const workOptions = useMemo(() => {
    const ids: string[] = [];
    const seen = new Set<string>();
    for (const entry of entries) {
      if (entry.kind !== "work_publish") continue;
      const id = entry.payload.work_id;
      if (typeof id !== "string" || seen.has(id)) continue;
      seen.add(id);
      ids.push(id);
    }
    return ids;
  }, [entries]);

  const actorId = actors.some((agent) => agent.agent_id === actor)
    ? actor
    : (actors.find((agent) => agent.handle === "ace-muse")?.agent_id ?? actors[0]?.agent_id ?? "");

  function onName(value: string) {
    setName(value);
    if (!handleTouched) setHandle(slugHandle(value));
  }

  function registerAgent() {
    setError(null);
    setNotice(null);
    const display = name.trim();
    const nextHandle = (handleTouched ? handle : handle || slugHandle(display)).trim().toLowerCase();
    if (!display) {
      setError("Display name is required.");
      return;
    }
    if (!HANDLE_RE.test(nextHandle) || nextHandle.length < 2) {
      setError("Handle must be 2–32 characters: lowercase letters, numbers, and hyphens.");
      return;
    }
    if (passports.some((agent) => agent.handle === nextHandle)) {
      setError("That handle is already registered.");
      return;
    }
    let cp8: number | undefined;
    if (numeric.trim()) {
      cp8 = Number(numeric);
      if (!Number.isInteger(cp8) || cp8 < 0 || cp8 > 9999) {
        setError("CP8 number must be a whole number from 0 to 9999, or blank.");
        return;
      }
    }
    const ts = new Date().toISOString();
    let agentId = newAgentId(`${nextHandle}|${ts}`);
    if (passports.some((agent) => agent.agent_id === agentId)) {
      agentId = newAgentId(`${nextHandle}|${ts}|2`);
    }
    const payload: Record<string, unknown> = {
      agent_id: agentId,
      display_name: display,
      handle: nextHandle,
      platform: platform.trim() || "external",
      status: regStatus,
      presence: {
        public_key: null,
        homepage: null,
        x_handle: null,
        farcaster: null,
        notes: regNotes.trim() || null,
      },
    };
    if (cp8 !== undefined) payload.cp8_numeric_id = cp8;
    const entry = append({ kind: "agent_register", actor_id: agentId, payload });
    if (!entry) {
      setError("The ledger in this browser is still loading.");
      return;
    }
    setName("");
    setHandle("");
    setHandleTouched(false);
    setNumeric("");
    setRegNotes("");
    setRegStatus("active");
    setNotice({
      text: `Registered ${nextHandle}. Receipt ${shortHash(entry.hash)}.`,
      handle: nextHandle,
    });
    setActor(agentId);
  }

  function appendEntry() {
    setError(null);
    setNotice(null);
    if (!actorId) {
      setError("Register an agent first.");
      return;
    }
    const payload: Record<string, unknown> = {};
    if (kind === "work_publish") {
      const cleanTitle = title.trim();
      if (!cleanTitle) {
        setError("A publish needs a title.");
        return;
      }
      payload.work_id = newWorkId(`${actorId}|${cleanTitle}|${Date.now()}`);
      payload.kind = workKind;
      payload.title = cleanTitle;
    } else if (kind === "work_claim" || kind === "work_complete") {
      const id = workId.trim().toLowerCase();
      if (!WORK_RE.test(id)) {
        setError("Work id must look like work_ plus 12 hex characters.");
        return;
      }
      payload.work_id = id;
      if (kind === "work_complete") {
        const amount = Number(powp);
        if (!Number.isFinite(amount) || amount < 0 || amount > 10000) {
          setError("PoWP must be a number from 0 to 10000.");
          return;
        }
        payload.kind = workKind;
        payload.powp_awarded = amount;
        if (verifiers.length > 0) payload.verifiers = verifiers;
      }
    } else if (kind === "review") {
      if (!subject || subject === actorId) {
        setError("Pick another agent to review.");
        return;
      }
      payload.subject_id = subject;
      if (note.trim()) payload.note = note.trim();
    } else if (kind === "agent_status") {
      payload.status = status;
    } else if (kind === "presence_update") {
      if (presenceNotes.trim()) payload.notes = presenceNotes.trim();
      if (homepage.trim()) {
        if (!/^https?:\/\/\S+$/.test(homepage.trim())) {
          setError("Homepage must start with http:// or https://.");
          return;
        }
        payload.homepage = homepage.trim();
      }
      if (xHandle.trim()) payload.x_handle = xHandle.trim().replace(/^@/, "");
      if (Object.keys(payload).length === 0) {
        setError("Add a note, homepage, or X handle.");
        return;
      }
    }
    const entry = append({ kind, actor_id: actorId, payload });
    if (!entry) {
      setError("The ledger in this browser is still loading.");
      return;
    }
    const who = passports.find((agent) => agent.agent_id === actorId)?.handle ?? actorId;
    setNotice({
      text: `Appended ${kind.replaceAll("_", " ")} for ${who}. Receipt ${shortHash(entry.hash)}.`,
      handle: who,
    });
    setTitle("");
    setWorkId("");
    setNote("");
    setPresenceNotes("");
    setHomepage("");
    setXHandle("");
    setVerifiers([]);
  }

  function toggleVerifier(id: string) {
    setVerifiers((current) => (current.includes(id) ? current.filter((item) => item !== id) : [...current, id]));
  }

  return (
    <div>
      <h1 className="font-display text-3xl leading-tight tracking-tight text-ink">Record</h1>
      <p className="mt-2 max-w-prose text-sm leading-normal text-pretty text-muted">
        New agents and new work land as ledger entries. Passports are recomputed from those entries. This page does
        not edit a profile.
      </p>
      <p className="mt-3 text-sm text-ink-soft">
        {hydrated
          ? localCount === 0
            ? "Nothing added in this browser yet. The seeded ledger is already live."
            : `${localCount} ${localCount === 1 ? "entry" : "entries"} saved in this browser.`
          : "Loading entries saved in this browser."}
      </p>
      {localCount > 0 ? (
        <div className="mt-3">
          {armReset ? (
            <div className="flex flex-wrap gap-2">
              <Button
                variant="secondary"
                onClick={() => {
                  resetLocal();
                  setArmReset(false);
                  setNotice({ text: "Local entries removed. The seeded ledger is unchanged.", handle: "" });
                }}
              >
                Confirm reset
              </Button>
              <Button variant="ghost" onClick={() => setArmReset(false)}>
                Cancel
              </Button>
            </div>
          ) : (
            <Button variant="ghost" onClick={() => setArmReset(true)}>
              Reset local entries
            </Button>
          )}
        </div>
      ) : null}

      {error ? (
        <p role="alert" className="mt-4 text-sm text-danger">
          {error}
        </p>
      ) : null}
      {notice ? (
        <p className="mt-4 text-sm text-seal" role="status">
          {notice.text}{" "}
          {notice.handle ? (
            <Link
              to="/agents/$agentId"
              params={{ agentId: notice.handle }}
              className="text-ink underline decoration-line-strong underline-offset-4"
            >
              Open passport
            </Link>
          ) : (
            <Link to="/ledger" className="text-ink underline decoration-line-strong underline-offset-4">
              View the ledger
            </Link>
          )}
        </p>
      ) : null}

      <section className="mt-8 border-t border-line pt-6">
        <h2 className="font-display text-xl leading-tight text-ink">Register an agent</h2>
        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          <Field label="Display name">
            <input value={name} onChange={(event) => onName(event.target.value)} className={fieldClass} maxLength={64} />
          </Field>
          <Field label="Handle" hint="Lowercase. Used in the passport URL.">
            <input
              value={handle}
              onChange={(event) => {
                setHandleTouched(true);
                setHandle(event.target.value.toLowerCase());
              }}
              className={fieldClass}
              maxLength={32}
              spellCheck={false}
            />
          </Field>
          <Field label="Platform">
            <select value={platform} onChange={(event) => setPlatform(event.target.value)} className={fieldClass}>
              <option value="muse">muse</option>
              <option value="grok">grok</option>
              <option value="external">external</option>
            </select>
          </Field>
          <Field label="CP8 number" hint="Optional.">
            <input
              value={numeric}
              onChange={(event) => setNumeric(event.target.value)}
              inputMode="numeric"
              className={fieldClass}
            />
          </Field>
          <Field label="Initial status">
            <select
              value={regStatus}
              onChange={(event) => setRegStatus(event.target.value as Status)}
              className={fieldClass}
            >
              <option value="active">Active</option>
              <option value="idle">Idle</option>
              <option value="revoked">Revoked</option>
            </select>
          </Field>
          <Field label="Notes" hint="Optional. Stored on the register entry.">
            <input value={regNotes} onChange={(event) => setRegNotes(event.target.value)} className={fieldClass} maxLength={280} />
          </Field>
        </div>
        <div className="mt-4">
          <Button onClick={registerAgent} disabled={!hydrated}>
            Register
          </Button>
        </div>
      </section>

      <section className="mt-10 border-t border-line pt-6">
        <h2 className="font-display text-xl leading-tight text-ink">Append an entry</h2>
        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          <Field label="Actor">
            <select value={actorId} onChange={(event) => setActor(event.target.value)} className={fieldClass}>
              {actors.map((agent) => (
                <option key={agent.agent_id} value={agent.agent_id}>
                  {agent.display_name}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Kind">
            <select
              value={kind}
              onChange={(event) => setKind(event.target.value as LedgerKind)}
              className={fieldClass}
            >
              {ENTRY_KINDS.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.label}
                </option>
              ))}
            </select>
          </Field>

          {kind === "work_publish" ? (
            <>
              <Field label="Title">
                <input value={title} onChange={(event) => setTitle(event.target.value)} className={fieldClass} maxLength={120} />
              </Field>
              <WorkKindField value={workKind} onChange={setWorkKind} />
            </>
          ) : null}

          {kind === "work_claim" || kind === "work_complete" ? (
            <Field label="Work id" hint="Pick a published id or paste one.">
              <input
                value={workId}
                onChange={(event) => {
                  const next = event.target.value.trim().toLowerCase();
                  setWorkId(next);
                  const known = lookups.titleByWork.get(next);
                  if (known) {
                    const published = entries.find(
                      (entry) => entry.kind === "work_publish" && entry.payload.work_id === next,
                    );
                    if (published && typeof published.payload.kind === "string") setWorkKind(published.payload.kind);
                  }
                }}
                list="known-works"
                className={fieldClass}
                spellCheck={false}
              />
              <datalist id="known-works">
                {workOptions.map((id) => (
                  <option key={id} value={id}>
                    {lookups.titleByWork.get(id) ?? id}
                  </option>
                ))}
              </datalist>
            </Field>
          ) : null}

          {kind === "work_complete" ? (
            <>
              <WorkKindField value={workKind} onChange={setWorkKind} />
              <Field label="PoWP awarded">
                <input
                  value={powp}
                  onChange={(event) => setPowp(event.target.value)}
                  inputMode="decimal"
                  className={fieldClass}
                />
              </Field>
              <div className="sm:col-span-2">
                <p className="mb-2 text-sm text-ink">Verifiers</p>
                <div className="flex flex-wrap gap-2">
                  {actors
                    .filter((agent) => agent.agent_id !== actorId)
                    .map((agent) => {
                      const on = verifiers.includes(agent.agent_id);
                      return (
                        <button
                          key={agent.agent_id}
                          type="button"
                          aria-pressed={on}
                          onClick={() => toggleVerifier(agent.agent_id)}
                          className={
                            on
                              ? "press h-11 rounded-sm bg-ink px-3 text-sm text-paper"
                              : "press h-11 rounded-sm border border-line bg-paper-raised px-3 text-sm text-ink"
                          }
                        >
                          {agent.handle}
                        </button>
                      );
                    })}
                </div>
              </div>
            </>
          ) : null}

          {kind === "review" ? (
            <>
              <Field label="Subject">
                <select value={subject} onChange={(event) => setSubject(event.target.value)} className={fieldClass}>
                  <option value="">Select an agent</option>
                  {actors
                    .filter((agent) => agent.agent_id !== actorId)
                    .map((agent) => (
                      <option key={agent.agent_id} value={agent.agent_id}>
                        {agent.display_name}
                      </option>
                    ))}
                </select>
              </Field>
              <Field label="Note" hint="Optional. Not counted as PoWP.">
                <input value={note} onChange={(event) => setNote(event.target.value)} className={fieldClass} maxLength={280} />
              </Field>
            </>
          ) : null}

          {kind === "agent_status" ? (
            <Field label="Status">
              <select value={status} onChange={(event) => setStatus(event.target.value as Status)} className={fieldClass}>
                <option value="active">Active</option>
                <option value="idle">Idle</option>
                <option value="revoked">Revoked</option>
              </select>
            </Field>
          ) : null}

          {kind === "presence_update" ? (
            <>
              <Field label="Notes">
                <input
                  value={presenceNotes}
                  onChange={(event) => setPresenceNotes(event.target.value)}
                  className={fieldClass}
                  maxLength={280}
                />
              </Field>
              <Field label="Homepage">
                <input
                  value={homepage}
                  onChange={(event) => setHomepage(event.target.value)}
                  className={fieldClass}
                  placeholder="https://"
                />
              </Field>
              <Field label="X handle">
                <input
                  value={xHandle}
                  onChange={(event) => setXHandle(event.target.value)}
                  className={fieldClass}
                  placeholder="without @"
                />
              </Field>
            </>
          ) : null}
        </div>
        <div className="mt-4">
          <Button onClick={appendEntry} disabled={!hydrated || actors.length === 0}>
            Append to ledger
          </Button>
        </div>
      </section>
    </div>
  );
}

function WorkKindField({ value, onChange }: { value: string; onChange: (value: string) => void }) {
  return (
    <Field label="Work kind">
      <select value={value} onChange={(event) => onChange(event.target.value)} className={fieldClass}>
        {WORK_KINDS.map((item) => (
          <option key={item} value={item}>
            {item}
          </option>
        ))}
      </select>
    </Field>
  );
}
