import { CLASS_META, type EvidenceClass } from "@/lib/data/types";
import { cn } from "@/lib/utils";

export function ClassChip({
  cls,
  active = true,
  onClick,
  count,
}: {
  cls: EvidenceClass;
  active?: boolean;
  onClick?: () => void;
  count?: number;
}) {
  const meta = CLASS_META[cls];
  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={onClick ? active : undefined}
      className={cn(
        "inline-flex h-9 items-center gap-2 rounded-sm px-2.5 font-mono text-[11px] uppercase tracking-[0.12em] transition-[opacity,transform] duration-150 ease-out active:scale-[0.96]",
        active ? "opacity-100" : "opacity-40",
      )}
      style={{
        color: meta.token,
        boxShadow: `inset 0 0 0 1px color-mix(in oklab, ${meta.token} 45%, transparent)`,
        background: `color-mix(in oklab, ${meta.token} ${active ? 16 : 6}%, transparent)`,
      }}
    >
      <span
        className="size-1.5 rounded-full"
        style={{ background: meta.token }}
        aria-hidden
      />
      {meta.short}
      {count !== undefined ? (
        <span className="tabular text-fg-muted">{count}</span>
      ) : null}
    </button>
  );
}

export function ClassMark({ cls }: { cls: EvidenceClass }) {
  const meta = CLASS_META[cls];
  return (
    <span
      className="inline-flex items-center gap-1.5 font-mono text-[10px] uppercase tracking-[0.14em]"
      style={{ color: meta.token }}
    >
      <span
        className="size-1.5 rounded-full"
        style={{ background: meta.token }}
        aria-hidden
      />
      {meta.label}
    </span>
  );
}
