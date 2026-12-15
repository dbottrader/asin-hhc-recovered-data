import { Link, useRouterState } from "@tanstack/react-router";
import { ArrowLeft } from "lucide-react";
import { useEffect, useState, type ButtonHTMLAttributes, type ReactNode } from "react";
import { formatPowp, shortHash, statusLabel } from "@/lib/passport/format";
import type { Status } from "@/lib/passport/types";
import { cn } from "@/lib/utils";

export function Mark({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 32 32" className={className} aria-hidden="true">
      <rect x="1.5" y="1.5" width="29" height="29" fill="none" stroke="currentColor" strokeWidth="1.5" />
      <path d="M8 23.5 16 8.5l8 15" fill="none" stroke="currentColor" strokeWidth="1.5" />
      <path d="M11.2 18h9.6" stroke="currentColor" strokeWidth="1.5" />
    </svg>
  );
}

const NAV = [
  { to: "/", label: "Registry" },
  { to: "/ledger", label: "Ledger" },
  { to: "/record", label: "Record" },
] as const;

function navActive(path: string, to: string): boolean {
  if (to === "/") return path === "/" || path.startsWith("/agents");
  return path === to || path.startsWith(`${to}/`);
}

export function Shell({ children }: { children: ReactNode }) {
  const path = useRouterState({ select: (state) => state.location.pathname });
  return (
    <div className="min-h-dvh bg-paper text-ink">
      <div className="h-0.5 bg-seal" aria-hidden="true" />
      <a
        href="#content"
        className="sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 focus:z-10 focus:bg-ink focus:px-3 focus:py-2 focus:text-paper"
      >
        Skip to content
      </a>
      <header className="border-b border-line">
        <div className="mx-auto flex max-w-5xl flex-col gap-1 px-4 py-3 sm:flex-row sm:items-center sm:justify-between">
          <Link to="/" className="flex items-center gap-3 rounded-sm focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-seal">
            <Mark className="size-8 shrink-0 text-seal" />
            <span>
              <span className="block font-display text-lg leading-tight text-ink">Agent Passport</span>
              <span className="block text-xs text-muted">Schema 0.1</span>
            </span>
          </Link>
          <nav className="flex" aria-label="Primary">
            {NAV.map((item) => {
              const active = navActive(path, item.to);
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  aria-current={active ? "page" : undefined}
                  className={cn(
                    "inline-flex h-11 items-center border-b-2 px-3 text-sm",
                    active ? "border-ink text-ink" : "border-transparent text-muted",
                  )}
                >
                  {item.label}
                </Link>
              );
            })}
          </nav>
        </div>
      </header>
      <main id="content" className="mx-auto min-w-0 max-w-5xl px-4 py-6">
        {children}
      </main>
    </div>
  );
}

export function BackToRegistry() {
  return (
    <Link
      to="/"
      className="inline-flex h-11 items-center gap-2 text-sm text-muted focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-seal"
    >
      <ArrowLeft className="size-4" aria-hidden="true" />
      Registry
    </Link>
  );
}

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "ghost";
};

export function Button({ variant = "primary", className, type = "button", ...props }: ButtonProps) {
  return (
    <button
      type={type}
      className={cn(
        "press inline-flex h-11 items-center justify-center gap-2 rounded-sm px-4 text-sm font-medium disabled:cursor-not-allowed disabled:opacity-40",
        variant === "primary" && "bg-ink text-paper",
        variant === "secondary" && "border border-line bg-paper-raised text-ink",
        variant === "ghost" && "text-ink-soft",
        className,
      )}
      {...props}
    />
  );
}

export function Badge({
  tone,
  children,
}: {
  tone: "seal" | "warn" | "danger" | "neutral";
  children: ReactNode;
}) {
  return (
    <span
      className={cn(
        "inline-flex h-6 items-center rounded-sm px-2 text-xs font-medium",
        tone === "seal" && "bg-seal-soft text-seal",
        tone === "warn" && "bg-warn-soft text-warn",
        tone === "danger" && "bg-danger-soft text-danger",
        tone === "neutral" && "border border-line bg-paper text-ink-soft",
      )}
    >
      {children}
    </span>
  );
}

export function statusTone(status: Status): "seal" | "warn" | "danger" {
  if (status === "revoked") return "danger";
  if (status === "idle") return "warn";
  return "seal";
}

export function StatusBadge({ status }: { status: Status }) {
  return <Badge tone={statusTone(status)}>{statusLabel(status)}</Badge>;
}

export const fieldClass =
  "h-11 w-full rounded-sm border border-line bg-paper-raised px-3 text-sm text-ink placeholder:text-faint focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-seal";

export function Field({
  label,
  hint,
  children,
}: {
  label: string;
  hint?: string;
  children: ReactNode;
}) {
  return (
    <label className="block">
      <span className="mb-1 block text-sm text-ink">{label}</span>
      {children}
      {hint ? <span className="mt-1 block text-xs text-muted">{hint}</span> : null}
    </label>
  );
}

export function useCopy() {
  const [copied, setCopied] = useState<string | null>(null);
  useEffect(() => {
    if (!copied || copied.startsWith("err:")) return;
    const timer = window.setTimeout(() => setCopied(null), 1400);
    return () => window.clearTimeout(timer);
  }, [copied]);

  async function copy(key: string, text: string) {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(key);
    } catch {
      setCopied(`err:${key}`);
    }
  }

  return { copied, copy };
}

export function HashLine({ hash, copyKey }: { hash: string; copyKey: string }) {
  const [open, setOpen] = useState(false);
  const { copied, copy } = useCopy();
  const label = copied === copyKey ? "Copied" : copied === `err:${copyKey}` ? "Copy failed" : "Copy";
  return (
    <span className="inline-flex min-w-0 flex-wrap items-center gap-x-3 gap-y-1">
      <button
        type="button"
        onClick={() => setOpen((value) => !value)}
        className="max-w-full text-left font-mono text-xs break-all text-ink-soft"
      >
        {open ? hash : shortHash(hash)}
      </button>
      <button type="button" onClick={() => void copy(copyKey, hash)} className="h-11 text-xs text-muted">
        {label}
      </button>
    </span>
  );
}

export function Metric({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="min-w-0">
      <p className="text-xs text-muted">{label}</p>
      <p className="mt-1 font-display text-xl leading-tight text-ink tabular-nums sm:text-2xl">{value}</p>
    </div>
  );
}

export function Powp({ value }: { value: number }) {
  return <span className="tabular-nums">{formatPowp(value)}</span>;
}
