import { createFileRoute } from "@tanstack/react-router";
import { useMemo, useState } from "react";
import { ClassChip } from "@/components/class-chip";
import { Shell } from "@/components/shell";
import { Button } from "@/components/ui/button";
import { interrogateConvergence } from "@/lib/ai/interrogate";
import { detectConvergences, nullModel } from "@/lib/analysis/converge";
import { formatSpan, freezeSnapshot } from "@/lib/analysis/receipts";
import { EVENTS, EVENTS_BY_ID } from "@/lib/data/events";
import { FRAMES } from "@/lib/data/frames";
import {
  CLASS_META,
  EVIDENCE_CLASSES,
  type Convergence,
} from "@/lib/data/types";
import { filterEvents, frameById, useAtlas } from "@/lib/store";
import { cn } from "@/lib/utils";

export const Route = createFileRoute("/converge")({ component: ConvergePage });

function ConvergePage() {
  const frameId = useAtlas((s) => s.frameId);
  const enabled = useAtlas((s) => s.enabled);
  const sigmaK = useAtlas((s) => s.sigmaK);
  const minClasses = useAtlas((s) => s.minClasses);
  const requireGeo = useAtlas((s) => s.requireGeo);
  const convergeId = useAtlas((s) => s.convergeId);
  const setFrame = useAtlas((s) => s.setFrame);
  const toggleClass = useAtlas((s) => s.toggleClass);
  const setSigmaK = useAtlas((s) => s.setSigmaK);
  const setMinClasses = useAtlas((s) => s.setMinClasses);
  const setRequireGeo = useAtlas((s) => s.setRequireGeo);
  const setConverge = useAtlas((s) => s.setConverge);

  const frame = frameById(frameId);
  const events = useMemo(
    () => filterEvents(EVENTS, frame, enabled, ""),
    [frame, enabled],
  );

  const opt = useMemo(
    () => ({
      start: frame.start,
      end: frame.end,
      sigmaK,
      minClasses,
      enabled: EVIDENCE_CLASSES.filter((c) => enabled[c]),
      requireGeo,
    }),
    [frame, sigmaK, minClasses, enabled, requireGeo],
  );

  const clusters = useMemo(() => detectConvergences(events, opt), [events, opt]);
  const selected = clusters.find((c) => c.id === convergeId) ?? clusters[0] ?? null;
  const nullRes = useMemo(() => nullModel(events, opt), [events, opt]);

  return (
    <Shell>
      <div className="flex flex-col gap-5">
        <header>
          <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-fg-subtle">
            Candidate finder · not a verdict
          </p>
          <h1 className="font-display mt-1 text-3xl text-fg sm:text-4xl">
            Converge
          </h1>
          <p className="mt-2 max-w-2xl text-sm leading-relaxed text-fg-muted">
            Independent streams are tested for temporal overlap after dating
            uncertainty is expanded. A cluster is a question. The null model
            asks whether the same controls would light up on shuffled years.
          </p>
        </header>

        <div className="-mx-4 flex gap-1 overflow-x-auto px-4 sm:mx-0 sm:px-0">
          {FRAMES.map((f) => (
            <button
              key={f.id}
              type="button"
              onClick={() => setFrame(f.id)}
              className={cn(
                "h-11 shrink-0 rounded-sm px-3 text-sm",
                f.id === frameId ? "bg-paper text-bg" : "text-fg-muted hover:bg-bg-subtle",
              )}
            >
              {f.label}
            </button>
          ))}
        </div>

        <div className="grid gap-3 rounded-xl bg-bg-elevated p-4 shadow-[0_0_0_1px_color-mix(in_oklab,var(--color-fg)_10%,transparent)] md:grid-cols-3">
          <label className="block">
            <span className="font-mono text-[10px] uppercase tracking-[0.16em] text-fg-subtle">
              Dating expansion × {sigmaK.toFixed(1)}
            </span>
            <input
              type="range"
              min={0.5}
              max={3}
              step={0.1}
              value={sigmaK}
              onChange={(e) => setSigmaK(Number(e.target.value))}
              className="mt-3 w-full accent-accent"
            />
            <p className="mt-2 text-xs text-fg-muted">
              Widen σ to see which clusters are dating artifacts.
            </p>
          </label>
          <label className="block">
            <span className="font-mono text-[10px] uppercase tracking-[0.16em] text-fg-subtle">
              Minimum classes · {minClasses}
            </span>
            <input
              type="range"
              min={2}
              max={5}
              step={1}
              value={minClasses}
              onChange={(e) => setMinClasses(Number(e.target.value))}
              className="mt-3 w-full accent-accent"
            />
            <p className="mt-2 text-xs text-fg-muted">
              Two classes is adjacency. Three or more may be a candidate.
            </p>
          </label>
          <label className="flex items-start gap-3 pt-1">
            <input
              type="checkbox"
              checked={requireGeo}
              onChange={(e) => setRequireGeo(e.target.checked)}
              className="mt-1 size-4 accent-accent"
            />
            <span>
              <span className="block text-sm text-fg">Require geographic bonus</span>
              <span className="mt-1 block text-xs text-fg-muted">
                Only keep clusters with two stated positions within 1,600 km.
              </span>
            </span>
          </label>
        </div>

        <div className="flex flex-wrap gap-1.5">
          {EVIDENCE_CLASSES.map((c) => (
            <ClassChip
              key={c}
              cls={c}
              active={enabled[c]}
              onClick={() => toggleClass(c)}
            />
          ))}
        </div>

        <div className="grid gap-3 sm:grid-cols-3">
          <Stat label="Observed clusters" value={String(nullRes.observed)} />
          <Stat label="Null mean (shuffled years)" value={String(nullRes.mean)} />
          <Stat
            label={`P(null ≥ observed) · ${nullRes.trials} trials`}
            value={nullRes.pGreaterOrEqual.toFixed(3)}
          />
        </div>
        <p className="text-xs leading-relaxed text-fg-subtle">
          A low p-value means this window is denser than a random rearrangement
          of the same records. That is still not a mechanism, and it is not a
          promotion.
        </p>

        <div className="grid gap-4 lg:grid-cols-[minmax(0,1fr)_minmax(300px,0.9fr)]">
          <ul className="divide-y divide-border rounded-xl bg-bg-elevated shadow-[0_0_0_1px_color-mix(in_oklab,var(--color-fg)_10%,transparent)]">
            {clusters.length === 0 ? (
              <li className="px-4 py-10 text-sm text-fg-muted">
                No clusters under the current controls. That is a valid result.
              </li>
            ) : (
              clusters.map((c) => (
                <li key={c.id}>
                  <button
                    type="button"
                    onClick={() => setConverge(c.id)}
                    className={cn(
                      "flex w-full flex-col gap-1 px-4 py-3 text-left hover:bg-bg-subtle",
                      selected?.id === c.id && "bg-bg-subtle",
                    )}
                  >
                    <span className="flex items-center justify-between gap-3">
                      <span className="font-mono text-[10px] uppercase tracking-[0.14em] text-fg-subtle">
                        {c.status.replace("-", " ")} · score {c.score}
                      </span>
                      <span className="font-mono text-[10px] tabular text-fg-muted">
                        {formatSpan(c.yearStart, c.yearEnd)}
                      </span>
                    </span>
                    <span className="text-sm text-fg">{c.label}</span>
                    <span className="flex flex-wrap gap-1.5 pt-1">
                      {c.classes.map((cls) => (
                        <span
                          key={cls}
                          className="font-mono text-[10px] uppercase tracking-[0.12em]"
                          style={{ color: CLASS_META[cls].token }}
                        >
                          {CLASS_META[cls].short}
                        </span>
                      ))}
                    </span>
                  </button>
                </li>
              ))
            )}
          </ul>
          {selected ? <ClusterPanel cluster={selected} /> : (
            <div className="rounded-xl bg-bg-elevated p-5 text-sm text-fg-muted">
              Run the controls. Pick a cluster. Do not promote it.
            </div>
          )}
        </div>
      </div>
    </Shell>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg bg-bg-elevated p-4 shadow-[0_0_0_1px_color-mix(in_oklab,var(--color-fg)_10%,transparent)]">
      <p className="font-mono text-[10px] uppercase tracking-[0.16em] text-fg-subtle">
        {label}
      </p>
      <p className="font-display mt-2 text-3xl tabular text-fg">{value}</p>
    </div>
  );
}

function ClusterPanel({ cluster }: { cluster: Convergence }) {
  const members = cluster.eventIds
    .map((id) => EVENTS_BY_ID[id])
    .filter(Boolean);
  const [frozen, setFrozen] = useState<ReturnType<typeof freezeSnapshot> | null>(null);
  const [ai, setAi] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  function freeze() {
    const snap = freezeSnapshot({
      cluster: {
        id: cluster.id,
        label: cluster.label,
        status: cluster.status,
        score: cluster.score,
        caution: cluster.caution,
      },
      members: members.map((m) => ({
        id: m!.id,
        class: m!.class,
        title: m!.title,
        span: [m!.yearStart, m!.yearEnd],
        sigma: m!.datingSigmaYears,
        measured: m!.measured,
        notEquivalentTo: m!.notEquivalentTo,
        sources: m!.sources.map((s) => s.label),
        receipt: m!.receipt,
      })),
    });
    setFrozen(snap);
    setAi(null);
    setErr(null);
  }

  async function interrogate() {
    const snap =
      frozen ??
      freezeSnapshot({
        cluster,
        members: members.map((m) => ({
          id: m!.id,
          class: m!.class,
          title: m!.title,
          measured: m!.measured,
          notEquivalentTo: m!.notEquivalentTo,
        })),
      });
    if (!frozen) setFrozen(snap);
    setBusy(true);
    setErr(null);
    try {
      const res = await interrogateConvergence({
        data: { label: cluster.label, snapshot: snap.json },
      });
      if (!res.ok) setErr(res.error);
      else setAi(res.text);
    } catch {
      setErr("Interrogation did not complete.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="rounded-xl bg-bg-elevated p-5 shadow-[0_0_0_1px_color-mix(in_oklab,var(--color-fg)_10%,transparent)]">
      <p className="font-mono text-[10px] uppercase tracking-[0.16em] text-fg-subtle">
        {cluster.status.replace("-", " ")} · {cluster.classes.length} classes
        {cluster.geoBonus ? " · geo bonus" : ""}
      </p>
      <h2 className="font-display mt-2 text-2xl leading-tight text-fg">
        {cluster.label}
      </h2>
      <p className="mt-3 text-sm leading-relaxed text-fg-muted">{cluster.caution}</p>
      <ul className="mt-4 space-y-2">
        {members.map((m) => (
          <li key={m!.id} className="rounded-md bg-bg p-3">
            <p
              className="font-mono text-[10px] uppercase tracking-[0.12em]"
              style={{ color: CLASS_META[m!.class].token }}
            >
              {CLASS_META[m!.class].label}
            </p>
            <p className="mt-1 text-sm text-fg">{m!.title}</p>
            <p className="mt-1 text-xs leading-relaxed text-fg-muted">{m!.notEquivalentTo}</p>
          </li>
        ))}
      </ul>
      <div className="mt-4 flex flex-wrap gap-2">
        <Button variant="paper" onClick={freeze}>
          Freeze snapshot
        </Button>
        <Button onClick={() => void interrogate()} disabled={busy}>
          {busy ? "Interrogating…" : "Interrogate"}
        </Button>
      </div>
      {frozen ? (
        <p className="mt-3 break-all font-mono text-[11px] text-fg-muted">
          {frozen.hash}
        </p>
      ) : null}
      {err ? <p className="mt-3 text-sm text-danger">{err}</p> : null}
      {ai ? (
        <div className="mt-4 whitespace-pre-wrap text-sm leading-relaxed text-fg">
          {ai}
        </div>
      ) : null}
    </div>
  );
}
