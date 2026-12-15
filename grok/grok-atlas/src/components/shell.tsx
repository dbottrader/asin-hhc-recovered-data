import { Link, useRouterState } from "@tanstack/react-router";
import { ProtocolStrip } from "@/components/protocol";
import { cn } from "@/lib/utils";
import type { ReactNode } from "react";

const NAV = [
  { to: "/", label: "Atlas" },
  { to: "/converge", label: "Converge" },
  { to: "/cases", label: "Cases" },
  { to: "/now", label: "Now" },
  { to: "/method", label: "Method" },
] as const;

export function Shell({ children }: { children: ReactNode }) {
  const pathname = useRouterState({ select: (s) => s.location.pathname });

  return (
    <div className="flex min-h-dvh flex-col bg-bg text-fg">
      <header className="sticky top-0 z-20 border-b border-border bg-bg/90 backdrop-blur-sm">
        <div className="mx-auto flex max-w-[1400px] items-center gap-4 px-4 py-3 sm:px-6">
          <Link to="/" className="shrink-0 leading-none">
            <span className="font-display text-[1.65rem] tracking-tight text-fg">
              Strata
            </span>
            <span className="mt-0.5 block font-mono text-[10px] uppercase tracking-[0.22em] text-fg-subtle">
              Evidence atlas
            </span>
          </Link>
          <nav className="ml-auto flex items-center gap-0.5 overflow-x-auto">
            {NAV.map((item) => {
              const on =
                item.to === "/"
                  ? pathname === "/"
                  : pathname === item.to || pathname.startsWith(`${item.to}/`);
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  className={cn(
                    "relative flex h-11 items-center px-3 text-sm transition-colors duration-150",
                    on ? "text-fg" : "text-fg-muted hover:text-fg",
                  )}
                >
                  {item.label}
                  <span
                    className={cn(
                      "absolute inset-x-3 bottom-1 h-px bg-accent transition-opacity duration-150",
                      on ? "opacity-100" : "opacity-0",
                    )}
                  />
                </Link>
              );
            })}
          </nav>
        </div>
      </header>
      <main className="mx-auto w-full max-w-[1400px] flex-1 px-4 py-5 sm:px-6 sm:py-6">
        {children}
      </main>
      <footer className="hidden border-t border-border px-6 py-3 md:block">
        <div className="mx-auto flex max-w-[1400px] items-center justify-between gap-4">
          <ProtocolStrip compact />
          <p className="font-mono text-[10px] uppercase tracking-[0.14em] text-fg-subtle">
            Classes kept apart on purpose
          </p>
        </div>
      </footer>
    </div>
  );
}
