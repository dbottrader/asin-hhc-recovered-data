import { createFileRoute } from "@tanstack/react-router";
import { useEffect } from "react";
import { Shell } from "@/components/chrome";
import { MissingAgent, PassportView } from "@/components/passport-view";
import { seedPassport, useLedger } from "@/lib/passport/store";

export const Route = createFileRoute("/agents/$agentId")({
  loader: ({ params }) => {
    const passport = seedPassport(params.agentId);
    return { title: passport ? `${passport.display_name} · Agent Passport` : "Agent Passport" };
  },
  head: ({ loaderData }) => ({
    meta: [{ title: loaderData?.title ?? "Agent Passport" }],
  }),
  component: AgentPage,
});

function AgentPage() {
  const { agentId } = Route.useParams();
  const { find, entries, lookups } = useLedger();
  const passport = find(agentId);

  useEffect(() => {
    if (!passport) return;
    document.title = `${passport.display_name} · Agent Passport`;
  }, [passport]);

  return (
    <Shell>
      {passport ? (
        <PassportView passport={passport} entries={entries} lookups={lookups} />
      ) : (
        <MissingAgent refId={agentId} />
      )}
    </Shell>
  );
}
