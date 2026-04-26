# Course 4: Claude Code in Action

**What is this course?**
This course teaches you how to use Claude Code — Anthropic's terminal-based AI agent — as a real development partner that reads your codebase, writes code, runs tests, and automates parts of your workflow.

**Why does this course exist?**
Most developers use AI tools for one-off suggestions or autocomplete. Claude Code goes much further: it can understand your entire project, perform multi-step tasks, and operate with real autonomy in your development environment. This course teaches you to unlock that capability.

**What you'll be able to do after this course:**
- Give Claude Code complex multi-step development tasks
- Configure your project so Claude always has the right context
- Create custom slash commands for your team's workflows
- Connect Claude Code to external tools via MCP servers
- Automate pre/post actions with Hooks
- Use the Claude Code SDK in your own applications

---

## Module 1 — What Is Claude Code?

### What is Claude Code?

Claude Code is a command-line AI agent that runs in your terminal. Unlike a coding assistant that only suggests the next line, Claude Code can:

- Read and understand your entire codebase
- Write and edit files
- Run shell commands (with your approval)
- Run your tests and fix failures
- Search the web
- Interact with Git
- Call external tools through MCP

### Why does Claude Code exist?

Most AI coding tools are passive — they suggest, you decide, you type. Claude Code is active — you describe a goal, and Claude figures out the steps to achieve it. This handles an entire category of developer work that was previously too complex or tedious for AI assistance.

### Claude Code vs a Coding Assistant

| | Coding Assistant (e.g., Copilot) | Claude Code |
|--|----------------------------------|-------------|
| **What it sees** | The current file you're editing | Your entire repository |
| **What it does** | Suggests next lines | Reads, writes, runs, tests |
| **How you interact** | Tab to accept suggestions | Describe tasks in natural language |
| **Autonomy** | Passive — waits for you | Active — takes steps toward your goal |
| **Where it runs** | Inside your IDE | In your terminal |

### How Claude Code Works

```
1. You describe a task in the terminal
         ↓
2. Claude reads relevant files to understand context
         ↓
3. Claude proposes a plan
         ↓
4. You approve (or adjust the plan)
         ↓
5. Claude executes: edits files, runs commands
         ↓
6. Claude verifies: runs tests, checks output
         ↓
7. Task complete — or Claude loops if something failed
```

---

## Module 2 — Getting Hands On

### Installation

```bash
# Install Claude Code globally via npm
npm install -g @anthropic-ai/claude-code

# Confirm it installed correctly
claude --version
```

### Authentication

```bash
# Log in with your Anthropic account
claude auth login

# Or set your API key as an environment variable
export ANTHROPIC_API_KEY=sk-ant-your-key-here
```

### Starting Claude Code

```bash
# Navigate to your project and start an interactive session
cd my-project
claude

# Or pass a task directly and exit when done
claude "explain what this codebase does"
```

---

### CLAUDE.md — Giving Claude Permanent Project Context

**What is CLAUDE.md?**
A markdown file you create at the root of your project that Claude reads at the start of every session. It gives Claude the context it needs to work effectively in your specific project.

**Why is CLAUDE.md important?**
Without it, Claude starts every session knowing nothing about your project. It has to rediscover your tech stack, conventions, and architecture from scratch every time — wasting tokens and producing less accurate results. CLAUDE.md eliminates this overhead.

**What to put in CLAUDE.md:**

```markdown
# Project: Customer Portal API

## What This Is
A REST API for managing B2B customer subscriptions. Built with FastAPI and PostgreSQL.
Deployed on AWS ECS. ~50k API calls/day.

## Tech Stack
- Python 3.12
- FastAPI (async)
- SQLAlchemy 2.0 (async ORM)
- Alembic (database migrations)
- pytest + pytest-asyncio (testing)
- Docker (containerization)

## Architecture
- `src/api/` — route handlers (thin layer, no business logic)
- `src/services/` — business logic
- `src/models/` — SQLAlchemy models
- `src/schemas/` — Pydantic schemas for request/response
- `tests/` — mirrors the src/ structure

## Coding Conventions
- All endpoints return `{"data": ..., "error": null}` or `{"data": null, "error": "message"}`
- Use snake_case everywhere in Python
- Every new service method must have a unit test
- Never commit secrets — use environment variables via python-dotenv
- Feature branches only — never commit directly to main

## Common Commands
- Start dev server: `uvicorn src.main:app --reload`
- Run all tests: `pytest tests/ -v`
- Run migrations: `alembic upgrade head`
- Create migration: `alembic revision --autogenerate -m "description"`
- Lint: `ruff check src/`
```

**CLAUDE.md tips:**
- Explain the architecture in plain language, not just the tech stack
- Include the commands Claude will need to run
- List conventions explicitly — don't assume Claude will infer them
- Add a "what not to do" section if there are known pitfalls

---

### Referencing Files and Directories

Claude Code uses `@` to reference specific files or directories you want it to focus on:

```bash
# Reference a specific file
claude "explain this function" @src/services/auth.py

# Reference a whole directory
claude "find all TODO comments" @src/

# Reference multiple files
claude "check for inconsistencies between these" @src/models/user.py @src/schemas/user.py
```

Without `@`, Claude decides which files to read based on the task. With `@`, you're being explicit about what's relevant — this makes Claude faster and more accurate.

---

### Making Changes

When Claude proposes a code change:
1. Claude shows you a diff of the proposed edit
2. Claude asks for your approval before writing to disk
3. After writing, Claude can run your tests to verify the change works

You can configure which operations Claude can do automatically (without asking) in `.claude/settings.json`.

---

## Module 3 — Controlling Context

### What is Context in Claude Code?

Context is everything Claude knows at a given moment: the files it has read, the conversation history, the CLAUDE.md, and any files you referenced. Claude's context window is finite — it can't hold your entire codebase at once.

### Why Does Context Management Matter?

If Claude's context fills up with irrelevant information, it loses focus and makes mistakes. If the context is too stale (from a long session), Claude's earlier assumptions may no longer be correct. Managing context = keeping Claude sharp.

### Context Management Commands

```bash
/clear      # Clear all conversation history — start fresh with same project
/compact    # Compress conversation history into a summary (saves space, keeps gist)
/cost       # Show how many tokens have been used and the estimated cost
```

**When to use `/clear`:** When you're switching to a completely different task and the previous conversation is no longer relevant.

**When to use `/compact`:** When a session is getting long but you want to continue the same task with a fresh context budget.

---

### Custom Commands

**What are Custom Commands?**
Slash commands (`/command-name`) that you define for your project. Each command is a markdown file that contains instructions Claude follows when you invoke it.

**Why create Custom Commands?**
For workflows your team repeats often. Instead of describing the same process every session, encode it as a command. Everyone on the team gets a consistent, repeatable workflow.

**How to create a Custom Command:**

```bash
# Commands live in .claude/commands/
mkdir -p .claude/commands
```

```markdown
<!-- .claude/commands/review.md -->
---
name: review
description: Run a full pre-merge code review on staged changes
---

Review all staged changes (run `git diff --staged` to see them) and check for:

1. Security issues (hardcoded secrets, SQL injection, missing auth checks)
2. Logic errors or edge cases that aren't handled
3. Missing or inadequate error handling
4. Test coverage for new code paths

Format your findings as:
- **Critical** (must fix before merge)
- **Important** (should fix)
- **Minor** (optional improvements)
```

Invoke it:
```bash
claude /review
```

---

### MCP Servers with Claude Code

**What does connecting an MCP server to Claude Code do?**
It gives Claude Code access to the tools, resources, and prompts defined in that server. Claude can then use them just like any built-in capability.

**Why connect MCP servers to Claude Code?**
Claude Code's built-in tools (file read/write, bash, search) cover development tasks. MCP servers extend it with domain-specific capabilities: querying your production database, creating Jira tickets, checking your monitoring dashboards, etc.

```bash
# Add a local MCP server
claude mcp add my-db-tools -- python tools/db_server.py

# Add a remote MCP server (if it's hosted somewhere)
claude mcp add remote-tools --transport sse https://tools.internal.com/mcp

# See what servers are connected
claude mcp list

# Remove a server
claude mcp remove my-db-tools
```

Once added, Claude Code automatically uses the server's tools when relevant.

---

### GitHub Integration

Claude Code integrates with the `gh` CLI (GitHub CLI) to interact with GitHub directly:

```bash
claude "create a PR for the changes on this branch with a clear description"
claude "what are the failing CI checks on PR #42?"
claude "summarize all open issues assigned to me"
```

**Requirement:** Install and authenticate the GitHub CLI (`gh auth login`) first.

---

## Module 4 — Hooks and the SDK

### What Are Hooks?

**What:** Shell commands that Claude Code runs automatically in response to specific events during a session — before or after Claude uses a tool, or when Claude finishes responding.

**Why do Hooks exist?**
Some things should happen automatically every time Claude does something — format files after Claude writes them, run linting after code changes, notify you when a long task finishes. Without hooks you'd have to manually do these things after every Claude action. Hooks automate them.

**Important:** Hooks are shell commands that run outside of Claude's awareness. Claude doesn't know they ran. They're for your automation, not for communicating with Claude.

---

### When Hooks Fire

```
You give Claude a task
         ↓
[PreToolUse hook] ← fires before Claude uses any tool
         ↓
Claude uses a tool (reads a file, runs bash, writes code)
         ↓
[PostToolUse hook] ← fires after the tool completes
         ↓
Claude sends its response
         ↓
[Stop hook] ← fires when Claude finishes the response
```

| Hook Event | When It Fires |
|-----------|--------------|
| `PreToolUse` | Immediately before Claude uses any tool |
| `PostToolUse` | Immediately after a tool call completes |
| `Stop` | When Claude finishes its final response |
| `Notification` | When Claude sends you a notification |
| `SubagentStop` | When a subagent (spawned by Claude) finishes |

---

### Defining Hooks

**Where hooks are configured:**
- `.claude/settings.json` — project-level (shared with team via git)
- `~/.claude/settings.json` — user-level (personal, all projects)

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write",
        "hooks": [
          {
            "type": "command",
            "command": "prettier --write \"$CLAUDE_FILE_PATH\" 2>/dev/null || true"
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "echo 'Claude finished' | notify-send -"
          }
        ]
      }
    ]
  }
}
```

**What the `matcher` field does:**
Matchers filter which tool events trigger the hook. `"matcher": "Write"` means "only fire when Claude uses the Write tool." Omit the matcher entirely to fire on all events.

Common matchers:
- `"Write"` — fires when Claude writes a file
- `"Edit"` — fires when Claude edits a file
- `"Bash"` — fires when Claude runs a shell command
- *(omit)* — fires on every event of that type

---

### Environment Variables Available in Hooks

When a hook fires, these variables are set in the shell environment:

| Variable | Contains |
|----------|---------|
| `$CLAUDE_FILE_PATH` | Path of the file being written/edited |
| `$CLAUDE_TOOL_NAME` | Name of the tool Claude just called |
| `$CLAUDE_TOOL_INPUT` | The full JSON input passed to the tool |
| `$CLAUDE_SESSION_ID` | The current Claude Code session ID |

---

### Implementing a Hook Step by Step

**Goal:** Automatically run `black` (Python formatter) on any Python file Claude writes.

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write",
        "hooks": [
          {
            "type": "command",
            "command": "if [[ \"$CLAUDE_FILE_PATH\" == *.py ]]; then black \"$CLAUDE_FILE_PATH\"; fi"
          }
        ]
      }
    ]
  }
}
```

**What this does:** After every file write, check if it's a `.py` file. If it is, run `black` on it. The `|| true` is omitted here since `black` handles errors gracefully.

---

### Hook Gotchas (Important)

**1. Hooks run synchronously — slow hooks block Claude**
A hook that takes 30 seconds to run makes Claude wait 30 seconds before continuing. Keep hooks fast, or run slow operations in the background (`command &`).

**2. A hook that exits with non-zero status blocks the tool call**
If your hook exits with status 1 (error), Claude's tool call is blocked — the file won't be written, the command won't run. Use this intentionally (as a guard), but be careful with `|| true` to avoid accidental blocking.

**3. Hooks run with the same permissions as Claude Code**
If Claude Code can write anywhere, so can your hooks. Be thoughtful about what your hooks do.

**4. Claude doesn't know hooks ran**
Hooks are invisible to Claude. If your hook changes something (like reformatting a file), Claude doesn't know it happened. This is by design — hooks are for your automation layer.

**5. Changes require restarting Claude Code**
Hooks are read when Claude Code starts. If you edit `.claude/settings.json` mid-session, you need to restart for changes to take effect.

---

### Useful Hook Patterns

```bash
# Auto-format Python after Claude writes
"command": "black \"$CLAUDE_FILE_PATH\" 2>/dev/null || true"

# Auto-fix JS/TS linting after Claude writes
"command": "eslint --fix \"$CLAUDE_FILE_PATH\" 2>/dev/null || true"

# Run tests after any code change
# (PostToolUse, matcher: Write)
"command": "pytest tests/ -q --tb=short 2>&1 | tail -20"

# Log every bash command Claude runs
# (PreToolUse, matcher: Bash)
"command": "echo \"$(date '+%Y-%m-%d %H:%M:%S') | $CLAUDE_TOOL_INPUT\" >> ~/.claude/history.log"

# Block writes to sensitive files
# (PreToolUse, matcher: Write)
"command": "if [[ \"$CLAUDE_FILE_PATH\" == */.env* ]]; then echo 'Blocked: .env is protected'; exit 1; fi"

# Desktop notification when Claude finishes
# (Stop hook)
"command": "terminal-notifier -message 'Task complete' -title 'Claude Code'"
```

---

### The Claude Code SDK

**What is the Claude Code SDK?**
A programmatic interface that lets your own applications start, control, and interact with Claude Code as a subprocess. Instead of you typing tasks into the terminal, your code does it.

**Why use the SDK?**
When you want to integrate Claude Code into automated workflows — CI/CD pipelines, internal tools, custom UIs, quality gates. You're not replacing Claude Code; you're automating how it's invoked.

```python
import anthropic

# Initialize the SDK
sdk = anthropic.ClaudeCode()

# Run a single task
result = sdk.run(
    prompt="Review this file for security vulnerabilities",
    files=["src/auth/login.py"]
)
print(result.output)
```

#### Persistent Sessions

**What is a session in the SDK?**
A persistent conversation context that lets you chain multiple requests, just like an interactive terminal session. Claude remembers what it learned from earlier requests in the same session.

```python
# Session maintains context across multiple calls
with sdk.session() as session:
    session.run("Read and understand the project structure")
    session.run("Find all places where user input is not sanitized")
    session.run("Fix the most critical issue and write a test for it")
```

**Why use sessions?**
Without sessions, each SDK call starts from zero. With sessions, Claude builds up understanding across calls — essential for multi-step tasks.

#### SDK Use Cases

- **CI/CD integration:** Run automated code quality checks on every PR
- **Custom tooling:** Build an internal web UI on top of Claude Code
- **Batch processing:** Run Claude Code on hundreds of files programmatically
- **Quality gates:** Block merges if Claude detects certain issues

---

## Common Workflow Patterns

### Bug Fix Workflow

```bash
# Give Claude the error with context
claude "There's a TypeError on line 47 of src/services/payment.py when the order total is zero.
Error: 'NoneType' object has no attribute 'amount'
Here's the relevant stacktrace:" @logs/error.log @src/services/payment.py

# Claude reads the files, finds the bug, proposes a fix
# You review the diff, approve
# Claude applies the fix and runs the test suite
```

### Feature Development Workflow

```bash
claude "Add rate limiting to the /api/auth/login endpoint.
Requirements:
- Maximum 5 failed attempts per IP per 15 minutes
- Return 429 Too Many Requests with a Retry-After header
- Store rate limit state in Redis (already configured in src/cache.py)
- Write tests for both the happy path and the rate-limited path"
```

### Codebase Exploration Workflow

```bash
# Understand how something works before changing it
claude "Trace the full request flow from when a user submits a payment to when the confirmation email is sent. Include every function and service involved."

# Understand impact before refactoring
claude "If I change the User model's id field from integer to UUID, what would break? List every file that would need to change."
```

### Pre-Merge Review Workflow

```bash
# Using a custom command
claude /review

# Or directly
claude "Review all staged changes. Focus on: security vulnerabilities, missing error handling, and anything that could fail in production."
```

---

## Quick Reference

```bash
# Start interactive session
claude

# Inline task
claude "describe the task"

# Reference files
claude "task" @file.py @directory/

# Custom commands
claude /command-name

# Context management
/clear          # wipe conversation history
/compact        # compress history to summary
/cost           # show token usage

# MCP server management
claude mcp add name -- python server.py
claude mcp list
claude mcp remove name

# Settings
claude config list
claude config set key value
```

---

## Key Takeaways

1. **Claude Code is a dev agent**, not autocomplete — give it goals, not just questions
2. **CLAUDE.md is your highest-leverage investment** — a good CLAUDE.md makes every session more accurate
3. **Use `@file` references** to point Claude at exactly the right code
4. **Custom commands** are `/workflows` for your team — encode repeatable processes as commands
5. **Hooks run outside Claude's awareness** — they're for your automation (format, lint, notify), not for instructing Claude
6. **Hook gotcha:** A hook exiting with status 1 blocks the tool call — use intentionally as a guard
7. **MCP servers extend Claude Code** with any capability your backend can expose
8. **The SDK** lets you integrate Claude Code into automated pipelines and custom tooling
