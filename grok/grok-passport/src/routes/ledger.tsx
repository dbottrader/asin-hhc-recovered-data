import { createFileRoute } from "@tanstack/react-router";
import { Shell } from "@/components/chrome";
import { LedgerView } from "@/components/ledger-view";

export const Route = createFileRoute("/ledger")({
  head: () => ({ meta: [{ title: "Ledger · Agent Passport" }] }),
  component: LedgerPage,
});

function LedgerPage() {
  return (
    <Shell>
      <LedgerView />
    </Shell>
  );
}
