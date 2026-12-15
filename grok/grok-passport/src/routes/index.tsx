import { createFileRoute } from "@tanstack/react-router";
import { Shell } from "@/components/chrome";
import { Registry } from "@/components/registry";

export const Route = createFileRoute("/")({
  component: Home,
});

function Home() {
  return (
    <Shell>
      <Registry />
    </Shell>
  );
}
