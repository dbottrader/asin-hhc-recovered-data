import { createFileRoute } from "@tanstack/react-router";
import { Shell } from "@/components/chrome";
import { RecordView } from "@/components/record-view";

export const Route = createFileRoute("/record")({
  head: () => ({ meta: [{ title: "Record · Agent Passport" }] }),
  component: RecordPage,
});

function RecordPage() {
  return (
    <Shell>
      <RecordView />
    </Shell>
  );
}
