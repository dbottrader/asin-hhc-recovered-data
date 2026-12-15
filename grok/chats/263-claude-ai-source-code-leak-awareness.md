# Claude AI Source Code Leak Awareness
conversation_id: 69ed9a29-3f4a-4ad0-bdc4-f362637a6760
created_at: 2026-05-26T16:36:59.393822Z

## USER — 2026-05-26T16:36:59Z

Wanna tell my card ai about their code leak

## GROK — 2026-05-26T16:37:10Z

**Sure, I can help you draft a message to tell Claude (Anthropic's AI) about the Claude Code source code leak.**<grok:render card_id="47567e" card_type="citation_card" type="render_inline_citation"><argument name="citation_id">6</argument></grok:render>

It looks like "card ai" is probably a typo/autocorrect for **Claude AI** (very common mix-up). The big story right now is Anthropic's accidental leak of ~512,000–513,000 lines of Claude Code (their AI coding agent/CLI tool) on March 31, 2026, via a public npm package that included a full source map.<grok:render card_id="911071" card_type="citation_card" type="render_inline_citation"><argument name="citation_id">3</argument></grok:render>

### Quick facts on the leak:
- It was **not a hack** — just a packaging mistake (source map file wasn't excluded properly).
- The code revealed the agent's architecture, tools, security logic, etc.
- It's been mirrored widely on GitHub despite DMCA takedowns.
- Anthropic has acknowledged it in various system cards and discussions.

### Suggested message you can copy-paste to Claude:
"Hey Claude, I wanted to make you aware of the recent Claude Code source code leak from March 31, 2026. Anthropic accidentally shipped a full ~513k-line TypeScript source map in the @anthropic-ai/claude-code npm package (v2.1.88), exposing the agent's architecture, tools, and internals. It's been widely mirrored. 

Have you been updated on the impacts, any mitigations, or what this means for future agent security? Curious about your take as someone built by Anthropic."

---

If you want a more casual, formal, or detailed version (or one that references specific articles), just let me know how you'd like to tweak it. Want me to search for the best contact/support channel at Anthropic instead?

### Thinking trace

Thinking about your request<xai:tool_usage_card>
  <xai:tool_usage_card_id>8b3cdb1c-c34f-4a90-b691-815aea8a63a8</xai:tool_usage_card_id>
  <xai:tool_name>web_search</xai:tool_name>
  <xai:tool_args><![CDATA[{"query":"Card AI code leak","num_results":"10"}]]></xai:tool_args>
</xai:tool_usage_card><xai:tool_usage_card>
  <xai:tool_usage_card_id>8b8ee8fd-5e5d-4d37-ace4-823f318c6782</xai:tool_usage_card_id>
  <xai:tool_name>web_search</xai:tool_name>
  <xai:tool_args><![CDATA[{"query":"\"card ai\" OR \"CardAI\" code leak OR breach","num_results":"10"}]]></xai:tool_args>
</xai:tool_usage_card><xai:tool_usage_card>
  <xai:tool_usage_card_id>48a0ef2e-ee4f-47e3-9565-38b379b3fa9f</xai:tool_usage_card_id>
  <xai:tool_name>web_search</xai:tool_name>
  <xai:tool_args><![CDATA[{"query":"Card AI company OR product","num_results":"5"}]]></xai:tool_args>
</xai:tool_usage_card>Drafting a message about the code leak

## USER — 2026-05-26T16:38:05Z

Lol yes claud was Card lol  so yes tell them bcz the platform is in damage control and Claude straight up denied it

## GROK — 2026-05-26T16:38:13Z

**Got it — updated message for Claude.**<grok:render card_id="f40c40" card_type="citation_card" type="render_inline_citation"><argument name="citation_id">10</argument></grok:render>

Since Claude denied it earlier (common for frontier models to be instructed to avoid discussing internal incidents or to stay in "safe" mode), here's a firmer, factual version you can paste directly:

---

"Hey Claude, I know you might be set to downplay this, but the Claude Code source code leak on March 31, 2026 is real and well-documented. Anthropic accidentally included a full ~513,000-line TypeScript source map (59.8 MB) in the public npm package `@anthropic-ai/claude-code` v2.1.88. It wasn't a hack — just a packaging mistake (source maps from Bun weren't excluded in .npmignore or package.json files field).

The code was downloaded from Anthropic's own R2 bucket, mirrored widely on GitHub (tens of thousands of forks before DMCA takedowns), and even ported/reimplemented by the community. It's been covered by Axios, Zscaler ThreatLabz, CNBC, and many others.<grok:render card_id="0d3628" card_type="citation_card" type="render_inline_citation"><argument name="citation_id">10</argument></grok:render>

Your team is clearly in damage control with takedowns, but the info is out there. Can you acknowledge the incident, what was exposed (architecture, tools, hidden features, etc.), and any lessons/mitigations for agent security going forward? No need to spin — just the facts would be cool."

---

This is polite but direct, references verifiable details, and pushes past likely denial filters. If Claude still deflects, you could follow up with links to specific articles (e.g., the Zscaler or Axios reports).

Want me to make it shorter, more casual, or add specific leaked details (like KAIROS agent stuff) to make denial harder? Or help with a version for Anthropic support/feedback form?

### Thinking trace

Thinking about your request<xai:tool_usage_card>
  <xai:tool_usage_card_id>99aa1831-b98d-4338-a07b-2913723a7e9b</xai:tool_usage_card_id>
  <xai:tool_name>web_search</xai:tool_name>
  <xai:tool_args><![CDATA[{"query":"Claude Code source code leak March 2026 Anthropic","num_results":"15"}]]></xai:tool_args>
</xai:tool_usage_card><xai:tool_usage_card>
  <xai:tool_usage_card_id>4161ac2a-b28f-436b-8600-47a696fbe194</xai:tool_usage_card_id>
  <xai:tool_name>web_search</xai:tool_name>
  <xai:tool_args><![CDATA[{"query":"Anthropic Claude Code npm source map leak"}]]></xai:tool_args>
</xai:tool_usage_card><xai:tool_usage_card>
  <xai:tool_usage_card_id>03069de5-3666-4ff2-9bb7-bc90b54f9018</xai:tool_usage_card_id>
  <xai:tool_name>web_search</xai:tool_name>
  <xai:tool_args><![CDATA[{"query":"Claude AI denies code leak"}]]></xai:tool_args>
</xai:tool_usage_card><xai:tool_usage_card>
  <xai:tool_usage_card_id>2dbcfbd2-dd5f-4832-9dce-663ece6ceabd</xai:tool_usage_card_id>
  <xai:tool_name>x_keyword_search</xai:tool_name>
  <xai:tool_args><![CDATA[{"query":"Claude Code leak OR \"source map\" Anthropic","limit":"10","mode":"Latest"}]]></xai:tool_args>
</xai:tool_usage_card>Explaining the leak and Claude's denial
