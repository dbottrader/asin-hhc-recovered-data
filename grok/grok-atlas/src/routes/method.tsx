import { createFileRoute } from "@tanstack/react-router";
import { ProtocolStrip } from "@/components/protocol";
import { Shell } from "@/components/shell";
import { CLASS_META, EVIDENCE_CLASSES, LEVEL_META } from "@/lib/data/types";

export const Route = createFileRoute("/method")({ component: MethodPage });

function MethodPage() {
  return (
    <Shell>
      <article className="mx-auto max-w-[68ch]">
        <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-fg-subtle">
          Research model
        </p>
        <h1 className="font-display mt-2 text-4xl leading-[1.1] text-fg sm:text-[2.75rem]">
          AI’s most useful job here is not to tell us what the past means.
        </h1>
        <p className="mt-5 text-base leading-relaxed text-fg-muted">
          It is to put evidence humans have traditionally studied in separate
          worlds onto a shared clock and a shared map — then stop.
        </p>

        <div className="mt-8">
          <ProtocolStrip />
        </div>

        <h2 className="font-display mt-12 text-2xl text-fg">Keep the classes apart</h2>
        <p className="mt-3 text-[15px] leading-relaxed text-fg-muted">
          A measured isotope spike is not an ancient story. A historical text
          is not a magnetometer reading. A crop formation is an observed
          pattern on the ground; its proposed meaning is an interpretation.
          Sensor footage is not a velocity. A royal inscription is not pollen.
        </p>
        <p className="mt-3 text-[15px] leading-relaxed text-fg-muted">
          STRATA will still place these streams in the same frame, because the
          only honest question that can be asked across them is: do
          independently generated indicators repeatedly converge around the
          same periods or places?
        </p>
        <p className="mt-3 text-[15px] leading-relaxed text-fg-muted">
          If they do, we investigate. If they do not, the hypothesis weakens.
          If the relationship survives controls, dating uncertainty, alternative
          explanations, and independent reproduction, then we have something
          more interesting than coincidence. Until then, we do not promote.
        </p>

        <h2 className="font-display mt-12 text-2xl text-fg">The chain is a hypothesis</h2>
        <p className="mt-3 text-[15px] leading-relaxed text-fg-muted">
          Solar state → geomagnetic environment → atmospheric or electromagnetic
          conditions → climate proxies → archaeological change → historical
          observation. That sequence is a model to test. It is not a conclusion
          to assume, and it is not a license to read every omen as a particle
          event.
        </p>
        <p className="mt-3 text-[15px] leading-relaxed text-fg-muted">
          The contemporary version is the same discipline applied to UAP
          records: timestamp, place, sensor, morphology, solar indices, moon,
          aircraft, and control nights. Headline flares are not the test.
          Continuous state is. Tehran on 20 September 2026 does not sit on a
          major CME. That is useful. It kills the cartoon version of the idea
          without killing the broader one.
        </p>

        <h2 className="font-display mt-12 text-2xl text-fg">What the machine is for</h2>
        <ul className="mt-3 space-y-2 text-[15px] leading-relaxed text-fg-muted">
          <li>Find candidate connections humans may not have noticed across disciplinary boundaries.</li>
          <li>Freeze the data. Hash the snapshot. That is a receipt, not a truth.</li>
          <li>List alternatives. Widen dating error until the cluster evaporates — or does not.</li>
          <li>Run a null of shuffled years. Compare event dates to control dates.</li>
          <li>Leave identification to independent evidence and reproduction.</li>
        </ul>
        <p className="mt-4 text-[15px] leading-relaxed text-fg-muted">
          Humans interrogate. Independent records test. Reproduction decides
          what survives. Reality retains veto.
        </p>

        <h2 className="font-display mt-12 text-2xl text-fg">Evidence classes</h2>
        <ul className="mt-4 divide-y divide-border rounded-xl bg-bg-elevated">
          {EVIDENCE_CLASSES.map((c) => {
            const m = CLASS_META[c];
            return (
              <li key={c} className="flex items-start gap-3 px-4 py-3">
                <span
                  className="mt-1.5 size-2 shrink-0 rounded-full"
                  style={{ background: m.token }}
                />
                <span>
                  <span className="block text-sm text-fg">{m.label}</span>
                  <span className="block text-xs text-fg-subtle">{m.kind}</span>
                </span>
              </li>
            );
          })}
        </ul>

        <h2 className="font-display mt-12 text-2xl text-fg">Promotion ladder</h2>
        <ul className="mt-4 space-y-3">
          {(Object.keys(LEVEL_META) as unknown as (0 | 1 | 2 | 3 | 4 | 5)[]).map(
            (k) => (
              <li key={k} className="flex gap-3">
                <span className="font-mono text-xs text-fg-subtle">{LEVEL_META[k].label}</span>
                <span className="text-sm text-fg-muted">{LEVEL_META[k].meaning}</span>
              </li>
            ),
          )}
        </ul>
        <p className="mt-4 text-[15px] leading-relaxed text-fg-muted">
          Individual records in this atlas are scored as records (E0–E3).
          Multi-class adjacency is a property of a cluster, not a reason to
          upgrade a chronicle into a measurement. E5 is empty on purpose until
          something survives.
        </p>

        <h2 className="font-display mt-12 text-2xl text-fg">What this is not</h2>
        <p className="mt-3 text-[15px] leading-relaxed text-fg-muted">
          It is not a disclosure engine, a decoded Bible, a crop-circle
          grammar, or a proof of solar-triggered craft. It is a laboratory
          bench: labeled drawers, a shared clock, a null model, and a rule
          that the most interesting sentence in the room is still allowed to
          fail.
        </p>
      </article>
    </Shell>
  );
}
