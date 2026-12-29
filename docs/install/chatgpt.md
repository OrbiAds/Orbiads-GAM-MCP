# Install on ChatGPT

OrbiAds is a **skill for ChatGPT** — it connects ChatGPT to your Google Ad Manager account via an MCP connector.

## Prerequisites

- An OrbiAds account — [sign up free at orbiads.com](https://orbiads.com) (5 credits, no card required)
- Your GAM account connected in the OrbiAds dashboard
- **ChatGPT Business, Enterprise or Edu**, on the web. OpenAI does not list Free, Plus or Pro for custom MCP servers
- An admin or owner role; on Enterprise and Edu, a member allowed by an admin can also add it

---

## Step 1 — Add the server

1. Open [chatgpt.com/plugins](https://chatgpt.com/plugins)
2. Click **+**, then **Add custom MCP server**
3. Enter the name `OrbiAds`, paste `https://orbiads.com/mcp` under **Connection** and choose OAuth
4. Read and accept ChatGPT's warning, then choose **Create as a plugin**

Developer Mode is not needed.

---

## Step 2 — Sign in

Sign in with the Google account you use for OrbiAds.

---

## Step 3 — Use it in a chat

Install the plugin, open a new chat, type `@` and choose OrbiAds.

Steps checked against [OpenAI's documentation](https://help.openai.com/en/articles/12584461-developer-mode-and-full-mcp-connectors-in-chatgpt-beta) on December 29, 2026.

---

## Step 4 — Test

> *"Connect to my GAM account"*

ChatGPT should return your tenant and network information.

---

## Smoke checks

| Prompt | Expected result |
| --- | --- |
| *"What is my tenant ID?"* | Your OrbiAds tenant |
| *"List my GAM networks"* | Your GAM networks |
| *"Check inventory on the homepage 300x250 next week"* | An availability forecast |
