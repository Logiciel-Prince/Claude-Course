# Course 2: Introduction to Agent Skills

**What is this course?**
This course teaches you how to create reusable instruction files — called Skills — that Claude Code automatically applies when they're relevant, so you never have to repeat the same complex prompt again.

**Why does this course exist?**
Without Skills, every new Claude Code session starts from zero. You re-paste the same instructions, re-explain your conventions, and get inconsistent results. Skills solve this by storing your workflows as files in the repo — permanent, version-controlled, and shared across your team.

**What you'll be able to do after this course:**
- Write Skills that Claude applies automatically to the right tasks
- Organize complex workflows into modular, reusable files
- Share Skills with your team via the repository
- Troubleshoot when Skills aren't working as expected

---

## Module 1 — What Are Skills?

### What is a Skill?
A Skill is a markdown file with a special header (frontmatter) that tells Claude:
- What the skill is for
- Step-by-step instructions to follow
- Any output format or constraints

Claude reads the Skills available in your project and decides when to apply them based on the task you describe.

### Why do Skills exist?
Think about what happens without Skills:

| Without Skills | With Skills |
|----------------|-------------|
| Re-paste the same prompt every session | Write it once in a file, use it forever |
| Each team member prompts differently | Everyone uses the same method |
| Complex workflows live in your head | Workflows are documented and version-controlled |
| Claude needs re-explaining every time | Claude picks up context from the Skill file |

### How Claude Decides When to Use a Skill
Claude reads the `description` field at the top of each Skill file and decides whether the current task matches. You don't need to explicitly say "use skill X" — Claude figures it out from context. (You can also invoke a Skill manually if needed.)

---

## Module 2 — Creating Your First Skill

### What Does a Skill File Look Like?

Every Skill is a markdown file stored in `.claude/skills/` in your project. It has two parts:

1. **Frontmatter** — metadata at the top (between `---` lines) that Claude uses to identify and activate the skill
2. **Body** — the actual instructions Claude follows when the skill is active

```markdown
---
name: Code Review
description: Perform a thorough code review checking for security issues, performance problems, error handling, and test coverage when asked to review code or a pull request
version: 1.0
---

## Goal
Produce a structured code review that helps the developer improve their code before merging.

## Instructions

1. Check for security vulnerabilities (SQL injection, XSS, hardcoded secrets, missing auth checks)
2. Identify performance bottlenecks (N+1 queries, unnecessary loops, missing indexes)
3. Verify all error cases are handled (no silent failures, no bare except clauses)
4. Check that new logic has test coverage
5. Note any style guide violations

## Output Format

Return your review with these sections:
- **Summary:** 2–3 sentence overview of the code quality
- **Issues:** Bulleted list with severity (High / Medium / Low) for each issue
- **Suggestions:** Specific, actionable improvements

## What This Skill Does NOT Do
- Rewrite the code for the developer
- Review documentation or comments (focus on logic only)
```

---

### The Frontmatter Fields Explained

| Field | Required? | What It Does |
|-------|-----------|-------------|
| `name` | Yes | Human-readable name shown in skill lists |
| `description` | Yes | **Most important field.** This is how Claude decides when to activate the skill. Write it as a specific sentence describing the exact situation when this skill applies. |
| `version` | No | Helps you track changes over time |
| `author` | No | Useful for team accountability |

### How to Write a Good Description (Critical)

The `description` is the trigger. Claude matches it against the current task. Too vague and Claude never activates the skill or activates it wrongly.

**Too vague (bad):**
> `"Helps with code"`

Claude has no idea when to use this. It might activate for any coding question.

**Too broad (bad):**
> `"Runs when there is any code"`

This would activate constantly and interfere with everything.

**Specific and targeted (good):**
> `"Perform a structured code review checking for security vulnerabilities, performance issues, error handling, and test coverage when asked to review code or a pull request"`

This only activates when someone explicitly asks for a code review.

---

## Module 3 — Configuration and Multi-File Skills

### What is a Multi-File Skill?
A complex Skill can be split across multiple files. A main file references sub-files that contain detailed instructions for specific parts of the workflow.

### Why would you split a Skill into multiple files?
A skill file can grow very long. Splitting it makes each piece easier to:
- Read and understand
- Update independently
- Reuse in other skills

**Example: Code Review broken into sub-files**

```
.claude/skills/
├── code-review.md           ← main file (references the others)
├── code-review-security.md  ← detailed security checklist
└── code-review-style.md     ← your team's style guide rules
```

The main file can reference sub-files:
```markdown
---
name: Code Review
description: ...
includes:
  - code-review-security.md
  - code-review-style.md
---

## Core Instructions
Follow the security checklist in code-review-security.md and style rules in code-review-style.md.
Then produce a structured report.
```

### Skill Scope

**What is scope?**
Scope controls where a Skill is available.

| Scope | Where defined | Who can use it |
|-------|--------------|----------------|
| Project | `.claude/skills/` in the repo | Anyone who clones the repo |
| User | `~/.claude/skills/` | Only you, across all projects |

### Manual vs Automatic Activation

**Automatic (default):** Claude decides when to use the skill based on its description.

**Manual:** You explicitly invoke it with a slash command.

```markdown
---
name: Deploy Checklist
description: Walk through the pre-deployment checklist before any production deploy
activation: manual   # only runs when you type /deploy-checklist
---
```

---

## Module 4 — Skills vs Other Claude Code Features

### Why Does This Distinction Matter?
Claude Code has several ways to give it persistent instructions or automate behavior. Choosing the wrong tool leads to clutter, conflicts, or unexpected behavior.

---

### Skills vs CLAUDE.md

**What is CLAUDE.md?**
A single markdown file at the root of your project that Claude reads at the start of every session. It contains always-on project context: architecture decisions, tech stack, coding conventions, common commands.

**What is a Skill?**
A specific workflow or method Claude should follow for a particular type of task.

| | CLAUDE.md | Skill |
|-|-----------|-------|
| **When active?** | Always, every session | Only when the task matches |
| **Purpose** | Project context and global rules | Task-specific method |
| **Contains** | Tech stack, conventions, commands | Step-by-step workflow |
| **Example** | "We use FastAPI. Tests go in `/tests`. Never commit to main directly." | "When asked to write a test, follow this specific structure..." |

**Rule:** If it applies to everything in the project → CLAUDE.md. If it applies to one specific type of task → Skill.

---

### Skills vs Hooks

**What are Hooks?**
Shell commands that run automatically in response to Claude Code events (before a tool runs, after a file is written, when Claude stops). Covered in depth in Course 4.

**Key difference:**
- Skills = instructions Claude reads and follows
- Hooks = shell commands that execute outside of Claude's awareness

| | Skills | Hooks |
|-|--------|-------|
| **What runs** | Claude follows instructions | A shell command runs |
| **Claude knows?** | Yes | No |
| **Example** | "When reviewing code, check these 5 things" | "After every file write, run `prettier`" |

---

### Skills vs Subagents

**What are Subagents?**
Separate Claude instances that handle isolated subtasks in parallel. Covered more in Course 1 (Agents and Workflows).

| | Skills | Subagents |
|-|--------|-----------|
| **Instance** | Same Claude, extra instructions | Separate Claude instance |
| **Parallel?** | No | Yes |
| **Best for** | Adding method to a task | Delegating an independent subtask |

---

## Module 5 — Sharing Skills

### Why Share Skills?
If you've built a useful Skill, your teammates shouldn't have to rebuild it. Shared Skills create a standard way of working across the team.

### Method 1: Commit to the Repository (Simplest)

**What:** Put your Skills in `.claude/skills/` and commit them to git like any other file.

**Why this works:** Anyone who clones or pulls the repo automatically gets all the Skills. No setup required.

```
your-project/
├── .claude/
│   └── skills/
│       ├── code-review.md
│       ├── write-tests.md
│       └── generate-docs.md
├── src/
└── ...
```

**Best for:** Team-specific workflows, project-level conventions.

### Method 2: Claude Code Plugin

**What:** Package your Skills as an npm package that others can install.

**Why use this:** When your Skills are useful across many different projects, not just one repo. Users install once and the Skills are available everywhere.

```bash
# Users install your plugin like this
claude plugin install your-skills-package
```

**Best for:** General-purpose Skill libraries, shared across multiple repos.

### Method 3: Enterprise Deployment

**What:** A central platform team manages a Skills repository and distributes Skills to all developers via MDM or CI/CD automation.

**Why use this:** At company scale, you want to enforce consistent Skills without relying on every developer to manually install them.

**Best for:** Large organizations, compliance-sensitive environments.

---

### Best Practices When Sharing Skills

1. **Write a specific description** — the more precise, the fewer accidental activations
2. **Include examples** in the Skill body — show what good output looks like
3. **Document scope** — add a "What this skill does NOT do" section
4. **Version your skills** — `version: 1.2` so teams know which version they have
5. **Test before sharing** — run the Skill on 5–10 known inputs and verify the output

---

## Module 6 — Troubleshooting Skills

### Skill Not Activating

**Symptom:** You expect Claude to use the Skill but it doesn't.

**Causes and fixes:**

| Cause | Fix |
|-------|-----|
| Description is too vague | Rewrite it with specific trigger conditions |
| Skill file is in wrong location | Confirm it's in `.claude/skills/` |
| YAML frontmatter has syntax errors | Check for tabs (use spaces), correct indentation |
| `activation: manual` is set | Either remove it or invoke manually with `/skill-name` |

### Skill Activating When It Shouldn't

**Symptom:** The Skill fires on unrelated tasks.

**Cause:** The `description` is too broad.

**Fix:** Narrow the description. Add qualifiers like "only when asked to..." or "specifically for..." or list the exact trigger phrases.

### Instructions Being Ignored or Partially Followed

**Symptom:** Claude activates the Skill but skips some steps.

**Causes and fixes:**

| Cause | Fix |
|-------|-----|
| Instructions are too long | Break into numbered steps; cut anything non-essential |
| Instructions are ambiguous | Be more explicit; add examples |
| Conflicts with CLAUDE.md | Check for contradictions and resolve them |
| Context window too full | Simplify the Skill or clear conversation history |

### Debugging Workflow

```
1. Verify file location: ls .claude/skills/
2. Validate YAML: copy frontmatter into a YAML validator
3. Test manual activation: claude /skill-name
4. Simplify: strip to 3 steps, confirm they work, add more back gradually
5. Check for conflicts: compare with CLAUDE.md content
```

---

## Skill Template

Copy this to create a new Skill:

```markdown
---
name: [Short descriptive name]
description: [Specific sentence describing exactly when Claude should use this — include trigger words like "when asked to X" or "for tasks involving Y"]
version: 1.0
---

## Goal
[One sentence: what outcome does this Skill produce?]

## When to Use
[Explicit list of trigger conditions]

## Instructions

1. [First step — be specific]
2. [Second step]
3. [Third step]

## Output Format

[Describe the exact structure of the response]

## Example

**Input:** [Sample input]
**Output:** [What the response should look like]

## What This Skill Does NOT Do

- [Boundary 1]
- [Boundary 2]
```

---

## Key Takeaways

1. **Skills are files, not prompts** — they live in `.claude/skills/`, get committed to git, and persist across sessions
2. **The `description` field is the trigger** — Claude uses it to decide when to activate the skill; write it with care
3. **Skills vs CLAUDE.md** — CLAUDE.md is always-on project context; Skills are task-specific methods
4. **Skills vs Hooks** — Skills = instructions Claude follows; Hooks = shell commands that run outside Claude
5. **Multi-file Skills** let you compose complex workflows from modular pieces
6. **Sharing is just committing** — put Skills in `.claude/skills/` and anyone who clones the repo gets them
7. **Debug by simplifying** — strip the Skill to the minimum, confirm it works, add complexity back one step at a time
