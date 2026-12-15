import { createServerFn } from "@tanstack/react-start";

const SYSTEM = `You are a methodological interrogator for STRATA, a cross-domain evidence atlas.

Hard rules:
- Evidence classes must remain different evidence classes. Never convert a text into a measurement or a formation into a meaning.
- Pattern is not proof. Adjacency is not causation. A receipt is not a promotion.
- Capability is not authority. You find questions; you do not close cases.
- Offer competing hypotheses (H1…Hn), missing controls, dating-uncertainty failure modes, and what would weaken the cluster.
- If information is missing, say HOLD rather than filling it.
- Do not use mythic tone. Do not claim identification.
- Keep the reply under 500 words. Use short sections: What is actually measured; What is only adjacent; Competing readings; What would kill this; What is still missing.`;

export const interrogateConvergence = createServerFn({ method: "POST" })
  .validator((input: { label: string; snapshot: string }) => input)
  .handler(async ({ data }) => {
    const apiKey = [REDACTED]
    if (!apiKey) {
      return { ok: false as const, error: "AI interrogation is unavailable in this environment." };
    }

    const res = await fetch("https://api.x.ai/v1/chat/completions", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${apiKey}`,
      },
      body: JSON.stringify({
        model: "grok-4.5",
        max_tokens: 700,
        temperature: 0.2,
        messages: [
          { role: "system", content: SYSTEM },
          {
            role: "user",
            content: `Interrogate this frozen candidate. Do not promote it.\n\nLabel: ${data.label}\n\nSnapshot:\n${data.snapshot}`,
          },
        ],
      }),
    });

    if (!res.ok) {
      return { ok: false as const, error: `Interrogation failed (${res.status}).` };
    }

    const body = (await res.json()) as {
      choices: { message: { content: string } }[];
    };
    return { ok: true as const, text: body.choices[0]?.message.content ?? "" };
  });
