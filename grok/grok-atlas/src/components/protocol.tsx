const RULES = [
  "Capability ≠ Authority",
  "Pattern ≠ Proof",
  "No receipt = no promotion",
  "Reality retains veto",
];

export function ProtocolStrip({ compact = false }: { compact?: boolean }) {
  return (
    <p
      className={
        compact
          ? "flex flex-wrap gap-x-3 gap-y-1 font-mono text-[10px] uppercase tracking-[0.14em] text-fg-subtle"
          : "flex flex-wrap gap-x-4 gap-y-1 font-mono text-[11px] uppercase tracking-[0.16em] text-fg-muted"
      }
    >
      {RULES.map((r) => (
        <span key={r}>{r}</span>
      ))}
    </p>
  );
}
