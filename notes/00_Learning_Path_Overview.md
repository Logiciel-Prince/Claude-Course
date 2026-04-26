# Anthropic Academy — 4 Course Notes

## What Is This?

You completed the 4 official Anthropic Academy courses. These notes summarize every course so you can review any concept in minutes without rewatching videos.

---

## The 4 Courses and Why They're in This Order

Each course builds on the previous one:

```
Course 1 → Course 2 → Course 3 → Course 4
  API         Skills      MCP       Claude Code
```

| # | Course | What It's About | Notes File |
|---|--------|----------------|------------|
| 1 | Claude with the Anthropic API | How to call Claude from code, prompt it reliably, use tools, search your data, and build agents | [01_Claude_with_Anthropic_API.md](./01_Claude_with_Anthropic_API.md) |
| 2 | Introduction to Agent Skills | How to create reusable instruction files that Claude applies automatically | [02_Introduction_to_Agent_Skills.md](./02_Introduction_to_Agent_Skills.md) |
| 3 | Introduction to Model Context Protocol | How to connect Claude to external systems (databases, APIs, files) via a standard protocol | [03_Introduction_to_MCP.md](./03_Introduction_to_MCP.md) |
| 4 | Claude Code in Action | How to use Claude Code as a dev agent in your terminal, with hooks and the SDK | [04_Claude_Code_in_Action.md](./04_Claude_Code_in_Action.md) |

---

## What You Can Build After All 4 Courses

```
┌──────────────────────────────────────────────────────┐
│               YOUR AI-POWERED PRODUCT                │
│                                                      │
│  Claude API ──► handles conversation and reasoning   │
│  Tool Use   ──► Claude calls your functions          │
│  RAG        ──► Claude searches your documents       │
│  MCP        ──► Claude connects to external services │
│  Skills     ──► reusable workflows (no re-prompting) │
│  Claude Code──► AI dev agent in your terminal        │
│  Hooks      ──► automation that runs around Claude   │
└──────────────────────────────────────────────────────┘
```

---

## Key Terms Quick Reference

| Term | One-Line Definition |
|------|-------------------|
| **API** | How your code sends messages to Claude and gets responses |
| **System Prompt** | Instructions that define Claude's role before the conversation starts |
| **Tool Use** | Claude calls a function you defined; you run it and return the result |
| **RAG** | A pipeline that finds relevant documents and inserts them into Claude's prompt |
| **Prompt Caching** | Saving repeated static content so you don't re-process it on every call |
| **Workflow** | Pre-defined steps where you control what happens at each stage |
| **Agent** | Claude decides what steps to take and what tools to call to reach a goal |
| **Skill** | A markdown file in `.claude/skills/` with instructions Claude auto-applies |
| **CLAUDE.md** | Always-on project context file Claude reads at the start of every session |
| **MCP** | Model Context Protocol — standard for connecting Claude to external tools |
| **MCP Server** | A process that exposes tools, resources, and prompts over MCP |
| **MCP Client** | An app (Claude Desktop, Claude Code, or your code) that connects to MCP servers |
| **Tool (MCP)** | A function Claude can call to take action or get dynamic data |
| **Resource (MCP)** | Read-only data Claude can browse (files, schemas, docs) |
| **Prompt (MCP)** | A reusable prompt template with arguments |
| **Claude Code** | A terminal-based AI dev agent that reads code, writes files, and runs commands |
| **Hook** | A shell command that fires automatically on Claude Code lifecycle events |
| **Claude Code SDK** | A programmatic interface to control Claude Code from your own applications |
