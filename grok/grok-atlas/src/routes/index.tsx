import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useRef } from "react";
import { ClassChip } from "@/components/class-chip";
import { Inspector } from "@/components/inspector";
import { Positions } from "@/components/positions";
import { Shell } from "@/components/shell";
import { Timeline } from "@/components/timeline";
import { EVENTS, EVENTS_BY_ID } from "@/lib/data/events";
import { FRAMES } from "@/lib/data/frames";
import { EVIDENCE_CLASSES } from "@/lib/data/types";
import { filterEvents, frameById, useAtlas } from "@/lib/store";
import { cn } from "@/lib/utils";

export const Route = createFileRoute("/")({ component: AtlasPage });

function AtlasPage() {
  const frameId = useAtlas((s) => s.frameId);
  const enabled = useAtlas((s) => s.enabled);
  const selectedId = useAtlas((s) => s.selectedId);
  const query = useAtlas((s) => s.query);
  const setFrame = useAtlas((s) => s.setFrame);
  const toggleClass = useAtlas((s) => s.toggleClass);
  const select = useAtlas((s) => s.select);
  const setQuery = useAtlas((s) => s.setQuery);
  const inspectorRef = useRef<HTMLDivElement>(null);

  const frame = frameById(frameId);
  const events = useMemo(
    () => filterEvents(EVENTS, frame, enabled, query),
    [frame, enabled, query],
  );
  const selected = selectedId ? (EVENTS_BY_ID[selectedId] ?? null) : null;

  useEffect(() => {
    if (!selectedId) return;
    if (typeof window === "undefined") return;
    if (window.innerWidth >= 1024) return;
    inspectorRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, [selectedId]);

  const counts = useMemo(() => {
    const c: Record<string, number> = {};
    for (const k of EVIDENCE_CLASSES) c[k] = 0;
    for (const e of EVENTS) {
      if (e.yearEnd < frame.start || e.yearStart > frame.end) continue;
      c[e.class] = (c[e.class] ?? 0) + 1;
    }
    return c;
  }, [frame]);

  return (
    <Shell>
      <div className="flex flex-col gap-4">
        <div className="flex flex-col gap-3 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-fg-subtle">
              Shared clock · separate classes
            </p>
            <h1 className="font-display mt-1 text-3xl leading-none text-fg sm:text-4xl">
              {frame.label}
            </h1>
            <p className="mt-2 max-w-xl text-sm text-fg-muted">{frame.blurb}</p>
          </div>
          <label className="block w-full max-w-sm">
            <span className="sr-only">Search records</span>
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search title, place, tag"
              className="h-11 w-full rounded-md bg-bg-elevated px-3 text-sm text-fg shadow-[0_0_0_1px_color-mix(in_oklab,var(--color-fg)_12%,transparent)] placeholder:text-fg-subtle focus:outline-none focus:shadow-[0_0_0_1px_var(--color-accent)]"
            />
          </label>
        </div>

        <div className="-mx-4 flex gap-1 overflow-x-auto px-4 sm:mx-0 sm:px-0">
          {FRAMES.map((f) => {
            const on = f.id === frameId;
            return (
              <button
                key={f.id}
                type="button"
                onClick={() => setFrame(f.id)}
                className={cn(
                  "h-11 shrink-0 rounded-sm px-3 text-sm transition-colors duration-150",
                  on
                    ? "bg-paper text-bg"
                    : "text-fg-muted hover:bg-bg-subtle hover:text-fg",
                )}
              >
                {f.label}
              </button>
            );
          })}
        </div>

        <div className="flex flex-wrap gap-1.5">
          {EVIDENCE_CLASSES.map((c) => (
            <ClassChip
              key={c}
              cls={c}
              active={enabled[c]}
              onClick={() => toggleClass(c)}
              count={counts[c]}
            />
          ))}
        </div>

        <div className="grid items-start gap-4 lg:grid-cols-[minmax(0,1fr)_minmax(280px,360px)]">
          <div className="rounded-xl bg-bg-elevated p-2 shadow-[0_0_0_1px_color-mix(in_oklab,var(--color-fg)_10%,transparent)] sm:p-3">
            <Timeline
              frame={frame}
              events={events}
              enabled={enabled}
              selectedId={selectedId}
              onSelect={select}
            />
          </div>
          <div
            ref={inspectorRef}
            className="lg:sticky lg:top-20 lg:h-[calc(100dvh-6.5rem)]"
          >
            <Inspector event={selected} />
          </div>
        </div>

        <div className="grid gap-4 lg:grid-cols-[minmax(0,0.9fr)_minmax(0,1.1fr)]">
          <Positions events={events} selectedId={selectedId} onSelect={select} />
          <ul className="divide-y divide-border rounded-xl bg-bg-elevated shadow-[0_0_0_1px_color-mix(in_oklab,var(--color-fg)_10%,transparent)]">
            {events.length === 0 ? (
              <li className="px-4 py-8 text-sm text-fg-muted">
                No records in this frame with the current filters.
              </li>
            ) : (
              events
                .slice()
                .sort((a, b) => a.yearStart - b.yearStart)
                .map((e) => (
                  <li key={e.id}>
                    <button
                      type="button"
                      onClick={() => select(e.id)}
                      className={cn(
                        "flex w-full items-start gap-3 px-4 py-3 text-left transition-colors duration-150 hover:bg-bg-subtle",
                        selectedId === e.id && "bg-bg-subtle",
                      )}
                    >
                      <span
                        className="mt-1.5 size-2 shrink-0 rounded-full"
                        style={{ background: `var(--color-stream-${e.class})` }}
                      />
                      <span className="min-w-0 flex-1">
                        <span className="block text-sm text-fg">{e.title}</span>
                        <span className="mt-0.5 block font-mono text-[11px] text-fg-subtle">
                          {e.locationLabel}
                        </span>
                      </span>
                    </button>
                  </li>
                ))
            )}
          </ul>
        </div>
      </div>
    </Shell>
  );
}
