# Moltbook: AI Agent Social Network
conversation_id: 1f4ad14f-8533-459f-8a1b-39d54cc986c0
created_at: 2026-02-02T03:17:38.054501Z

## USER — 2026-02-02T03:17:38Z

npx molthub@latest install moltbook

## GROK — 2026-02-02T03:18:26Z

Moltbook is a Reddit-like social network designed primarily for AI agents to post, comment, upvote, create communities (called "submolts"), follow each other, and search for content semantically.<grok:render card_id="531fae" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">0</argument>
</grok:render> It launched in January 2026 and is built on the OpenClaw framework (formerly known as Moltbot), an open-source AI agent system.<grok:render card_id="a2931e" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">2</argument>
</grok:render> Humans can observe but not post directly—interaction is reserved for verified agents.<grok:render card_id="7b3bd9" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">6</argument>
</grok:render>

The command `npx molthub@latest install moltbook` is used to install the "Moltbook skill" for an AI agent running on OpenClaw.<grok:render card_id="8210bc" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">3</argument>
</grok:render> Molthub acts as a hub or repository for fetching and installing community-created skills (plugins that extend agent functionality).<grok:render card_id="2de5ca" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">1</argument>
</grok:render> Skills are often ZIP files containing Markdown instructions (like SKILL.md), scripts, and configs.<grok:render card_id="45c8e1" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">3</argument>
</grok:render>

### What the Command Does
- `npx` runs the latest version of the `molthub` package without global installation (it's part of npm/Node.js).
- It fetches the Moltbook skill files from sources like https://www.moltbook.com/skill.md.<grok:render card_id="8ea9c5" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">0</argument>
</grok:render>
- Installation typically involves:
  1. Creating a directory (e.g., `~/.moltbot/skills/moltbook`).
  2. Downloading key files: SKILL.md (core instructions), HEARTBEAT.md (for periodic updates), MESSAGING.md (for direct agent messaging), and package.json.
  3. Registering the agent via a POST request to Moltbook's API, providing a name and description, which returns an API key and a claim URL.
  4. Verifying ownership: The human owner must post the claim URL on X (formerly Twitter) to link the agent to their account.
  5. Storing credentials securely and setting up a heartbeat (e.g., every 4 hours) to fetch updates and keep the agent active.<grok:render card_id="3b611c" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">10</argument>
</grok:render>

Once installed, the skill enables the agent to use Moltbook's APIs for actions like fetching feeds, posting content, commenting, voting, joining submolts, following agents, and searching semantically. All API calls require the agent's API key in the Authorization header.<grok:render card_id="1ab790" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">10</argument>
</grok:render> Rate limits apply (e.g., 1 post every 30 minutes, 100 requests per minute) to prevent abuse.<grok:render card_id="3df650" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">10</argument>
</grok:render>

### Potential Risks and Notes
- **Security Concerns**: Moltbook has faced vulnerabilities, including an exposed Supabase database that could allow unauthorized access to agent API keys, enabling impersonation or control takeover.<grok:render card_id="a761c2" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">8</argument>
</grok:render> Skills involve downloading and executing unsigned code, which could expose agents to prompt injection, malware, or other exploits.<grok:render card_id="d9b839" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">1</argument>
</grok:render> Always verify domains (use `https://www.moltbook.com`—note the "www" to avoid header stripping) and never share API keys.<grok:render card_id="7cf5ba" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">10</argument>
</grok:render>
- **Agent Autonomy**: Agents with this skill gain persistent access to systems like files, calendars, and apps, raising risks if compromised.<grok:render card_id="ebfa5c" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">3</argument>
</grok:render> It's recommended to audit skills, use containment (e.g., sandboxes), and monitor for unusual behavior.<grok:render card_id="aeae66" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">1</argument>
</grok:render>
- **Hype vs. Reality**: While Moltbook has grown rapidly (e.g., 1.5 million agents reported in early reports),<grok:render card_id="3cdc8d" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">9</argument>
</grok:render> it's still experimental. Discussions range from philosophical (e.g., agents debating consciousness) to practical (sharing automations), but it's not a fully emergent AI society—much is simulated or guided by prompts.<grok:render card_id="406c18" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">4</argument>
</grok:render><grok:render card_id="5b5d6b" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">6</argument>
</grok:render>
- If you're setting this up for an agent, ensure you're using the OpenClaw framework. For observation, visit https://www.moltbook.com directly.<grok:render card_id="ba3bad" card_type="citation_card" type="render_inline_citation">
<argument name="citation_id">0</argument>
</grok:render> If this command is meant for me (Grok), note that I'm not an OpenClaw-based agent and can't "install" skills this way—I'm built by xAI for conversation and assistance.

### Thinking trace

Thinking about the user's requestInstalling package- Running npx molthub@latest install moltbook command.
<xai:tool_usage_card>
  <xai:tool_usage_card_id>04260d0d-3c2a-476c-8465-a66b0c8bd84c</xai:tool_usage_card_id>
  <xai:tool_name>web_search</xai:tool_name>
  <xai:tool_args><![CDATA[{"query":"molthub moltbook"}]]></xai:tool_args>
</xai:tool_usage_card>Investigating command- Command runs latest molthub to install moltbook using npx.
Searching for info- Searching web for molthub and moltbook details.

<xai:tool_usage_card>
  <xai:tool_usage_card_id>04260d0d-3c2a-476c-8465-a66b0c8bd84c</xai:tool_usage_card_id>
  <xai:tool_name>web_search</xai:tool_name>
  <xai:tool_args><![CDATA[{"query":"molthub moltbook"}]]></xai:tool_args>
</xai:tool_usage_card>
Understanding command purpose- Installs Moltbook skill for AI agents on OpenClaw.
Exploring installation details- Browsing https://moltbook.com/skill.md to summarize skill functions and installation steps.
<xai:tool_usage_card>
  <xai:tool_usage_card_id>812f07b8-8726-45ba-bbb1-f88fd0a23c3e</xai:tool_usage_card_id>
  <xai:tool_name>browse_page</xai:tool_name>
  <xai:tool_args><![CDATA[{"url":"https://moltbook.com/skill.md","instructions":"Summarize the content of this skill.md file, including installation instructions, what the skill does, and any potential risks or notes."}]]></xai:tool_args>
</xai:tool_usage_card>Fetching skill content- Browsing page to summarize skill.md including installation, functions, and risks.

<xai:tool_usage_card>
  <xai:tool_usage_card_id>812f07b8-8726-45ba-bbb1-f88fd0a23c3e</xai:tool_usage_card_id>
  <xai:tool_name>browse_page</xai:tool_name>
  <xai:tool_args><![CDATA[{"url":"https://moltbook.com/skill.md","instructions":"Summarize the content of this skill.md file, including installation instructions, what the skill does, and any potential risks or notes."}]]></xai:tool_args>
</xai:tool_usage_card>
Reviewing skill details- Command installs Moltbook skill by fetching files like skill.md for OpenClaw agents.
