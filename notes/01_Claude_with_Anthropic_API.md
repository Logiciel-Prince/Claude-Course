# Course 1: Claude with the Anthropic API

**What is this course?**
This course teaches you how to stop using Claude only through a chat interface and start embedding it directly into your own applications and products using code.

**Why does this course exist?**
The chat interface is great for personal use, but it has no memory between sessions, no connection to your data, and no ability to fit into automated workflows. The API lets Claude become a programmable component — something your code can call, control, and connect to everything else in your system.

**What you'll be able to do after this course:**
- Call Claude from any programming language
- Build chatbots, automation tools, and AI-powered features
- Make Claude use your own functions and search your own data
- Design multi-step AI workflows and agents

---

## Module 1 — Claude Models

### What are Claude models?
Claude comes in different versions, each with a different balance of speed, cost, and capability. Choosing the right one for your task matters.

### Why does this matter?
Using the most powerful model for every task wastes money. Using the cheapest model for complex tasks gives poor results. You need to match the model to the job.

### The Model Tiers

| Model | Speed | Cost | Best For |
|-------|-------|------|----------|
| **Haiku** | Fastest | Cheapest | Simple tasks, high-volume processing |
| **Sonnet** | Balanced | Moderate | Most production use cases |
| **Opus** | Slowest | Most expensive | Complex reasoning, critical decisions |

**Rule of thumb:** Start with Sonnet. Switch to Haiku if cost/speed is a bottleneck. Switch to Opus only when Sonnet isn't good enough.

---

## Module 2 — Accessing Claude with the API

### What is an API call?
An API call is how your code talks to Claude. You send a structured message (JSON) over HTTP, and Claude sends back a response. You don't need to understand HTTP deeply — the SDK handles it.

### Why use the SDK instead of raw HTTP?
The Anthropic Python SDK wraps all the HTTP complexity into simple Python functions. It handles authentication, retries, and response parsing for you.

### Getting an API Key

**What is an API key?**
A secret string that proves to Anthropic's servers that the request is coming from your account. Every API call must include it.

**Why keep it secret?**
Anyone with your API key can use Claude billed to your account. Never put it in your code directly — always load it from an environment variable.

```python
# .env file (never commit this to git)
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

```python
# In your code
import anthropic
import os

client = anthropic.Anthropic()  # automatically reads ANTHROPIC_API_KEY from env
```

---

### Making a Basic Request

```python
message = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "What is the capital of France?"}
    ]
)
print(message.content[0].text)  # "Paris"
```

**Key parameters explained:**
- `model` — which Claude version to use
- `max_tokens` — the maximum length of the response (controls cost and truncation)
- `messages` — the conversation history (list of role/content pairs)

---

### Multi-Turn Conversations

**What is a multi-turn conversation?**
A back-and-forth dialogue where Claude remembers what was said earlier. Unlike the chat UI, the API has no built-in memory — you must manually send the entire conversation history with every request.

**Why does this design exist?**
It makes the API stateless and simple. You own the conversation history, so you can store it, modify it, replay it, or share it however you want.

```python
messages = [
    {"role": "user",      "content": "My name is Alex."},
    {"role": "assistant", "content": "Hello Alex, nice to meet you!"},
    {"role": "user",      "content": "What's my name?"}
]
# Claude will correctly answer "Alex" because the history is included
```

---

### System Prompts

**What is a system prompt?**
A special instruction that sets Claude's behavior, persona, and rules before the conversation begins. It's separate from the user messages.

**Why use a system prompt?**
Without one, Claude behaves as a general assistant. With one, you can make Claude act as a customer support agent, a code reviewer, a data analyst — anything. It defines the context of the entire conversation.

```python
client.messages.create(
    model="claude-sonnet-4-6",
    system="You are a strict code reviewer. Only point out bugs and security issues. Do not give compliments.",
    messages=[{"role": "user", "content": "Review this function: def add(a,b): return a+b"}]
)
```

---

### Temperature

**What is temperature?**
A number (0.0 to 1.0) that controls how random or predictable Claude's responses are.

**Why does it matter?**
Some tasks need consistent, deterministic outputs (data extraction, classification). Others benefit from variety and creativity (brainstorming, story writing).

| Temperature | Output | Use When |
|-------------|--------|----------|
| `0.0` | Same answer every time | Classification, extraction, evals |
| `0.5` | Balanced | General use |
| `1.0` | Varied and creative | Writing, ideation |

---

### Response Streaming

**What is streaming?**
Instead of waiting for the complete response before displaying anything, streaming sends tokens (words) to you as Claude generates them — like watching someone type.

**Why use streaming?**
For long responses, streaming makes your app feel much faster. Users see the first word in milliseconds instead of waiting 10+ seconds for the full response.

```python
with client.messages.stream(
    model="claude-sonnet-4-6",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Write a short story"}]
) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)  # prints each word as it arrives
```

---

### Structured Data Output

**What is structured output?**
Getting Claude to return data in a consistent, machine-readable format (like JSON) instead of free-form prose.

**Why does this matter?**
If you're building an app that needs to process Claude's response programmatically (save to a database, pass to another function), you need predictable structure. Free-form text is hard to parse reliably.

```python
system = """
You extract information from text and return it as JSON only.
No explanation. No markdown. Just valid JSON.
"""

user = "John Smith is 34 years old and lives in New York."

# Claude returns: {"name": "John Smith", "age": 34, "city": "New York"}
```

---

## Module 3 — Prompt Evaluation

### What is prompt evaluation?
A systematic process of measuring how well your prompt performs across many different inputs — not just the one or two you tested manually.

### Why does this matter?
A prompt that works on your test case might fail on 20% of real inputs. Evals catch this before production. You can't improve what you can't measure.

### The Eval Workflow

```
1. Define the task clearly
        ↓
2. Build a test dataset (50–200 examples with expected outputs)
        ↓
3. Run your prompt on all examples
        ↓
4. Score each output (correct / incorrect / score 1-5)
        ↓
5. Measure overall score
        ↓
6. Change the prompt → re-run → compare scores
```

### Generating a Test Dataset

**What is a test dataset?**
A collection of inputs that represent the real variety of what users will send to your system — including normal cases, edge cases, and tricky inputs.

**Why generate it with Claude?**
Writing 100 diverse test cases manually takes hours. Claude can generate varied examples in minutes.

```python
# Ask Claude to generate test cases for you
prompt = """
Generate 20 diverse customer support messages that someone might send to a software company.
Include: simple questions, angry complaints, vague requests, and technical issues.
Return as a JSON array of strings.
"""
```

### Code-Based Grading

**What is it?**
A function you write that checks whether Claude's output is correct based on objective criteria.

**Why use it?**
Fast, cheap, and completely consistent. Great for tasks with clear right/wrong answers.

```python
def grade(output, expected):
    return output.strip().lower() == expected.strip().lower()
```

### Model-Based Grading

**What is it?**
Using Claude (or another LLM) as a judge to score responses based on a rubric.

**Why use it?**
Some quality dimensions — helpfulness, tone, clarity — can't be checked with a simple function. A model judge can evaluate these subjective qualities at scale.

```python
judge_prompt = f"""
Rate this customer support response 1-5 for helpfulness.
Return only the number.

Response to rate:
{model_output}
"""
```

---

## Module 4 — Prompt Engineering Techniques

### What is prompt engineering?
The practice of crafting your instructions to Claude in ways that consistently produce high-quality, reliable outputs.

### Why does prompting matter?
The same Claude model can give excellent or terrible results depending on how you phrase your request. Good prompting is the difference between a toy demo and a production-grade system.

---

### Technique 1: Be Clear and Direct

**What:** State exactly what you want. Don't hint or be vague.

**Why:** Claude tries to be helpful with ambiguous instructions, but it guesses. Explicit instructions eliminate guessing.

```
BAD:  "Help me with my email"
GOOD: "Rewrite this email to be more professional and concise. Keep it under 100 words."
```

---

### Technique 2: Use XML Tags for Structure

**What:** Wrap different parts of your prompt in XML-like tags to clearly separate context, instructions, and examples.

**Why:** Claude is trained to understand XML structure. Tags prevent Claude from confusing your data with your instructions — especially important when user input might contain conflicting instructions (prompt injection).

```xml
<system_prompt>
  <role>You are a financial analyst assistant.</role>
  <rules>
    - Only use data provided in the context tags
    - Express numbers with 2 decimal places
    - Flag any data that seems anomalous
  </rules>
</system_prompt>

<context>
  {user_provided_data}
</context>

<task>
  Analyze the revenue trends in the context above.
</task>
```

---

### Technique 3: Few-Shot Examples

**What:** Show Claude examples of the input-output pairs you expect before asking it to handle your actual input.

**Why:** Examples communicate the format, style, and logic you want far more precisely than instructions alone. One good example is often worth 10 sentences of instructions.

```
Classify the sentiment as Positive, Negative, or Neutral.

Input: "I absolutely love this product!"
Output: Positive

Input: "Shipping took forever and the box was damaged."
Output: Negative

Input: "Package arrived on time."
Output: Neutral

Now classify:
Input: "{user_message}"
Output:
```

---

### Technique 4: Chain of Thought

**What:** Ask Claude to reason through the problem step by step before giving a final answer.

**Why:** For complex tasks, jumping straight to an answer leads to errors. Making Claude "show its work" forces it to reason more carefully and catches mistakes.

```
Solve this step by step, showing your reasoning at each step.
Then give your final answer on the last line.

Problem: {problem}
```

---

## Module 5 — Tool Use

### What is Tool Use?
Tool use lets Claude call functions you define. Claude decides when a tool is needed, tells you which tool to call and with what arguments, you run the function, and Claude uses the result to continue.

### Why does Tool Use exist?
Claude's knowledge is frozen at its training cutoff and it can't take actions in the world. Tools solve both problems: Claude can call a weather API for real-time data, write to your database, send emails, or do anything else your code can do.

### The Tool Use Loop

```
You send a message to Claude
           ↓
Claude decides a tool is needed
           ↓
Claude responds with a "tool_use" block (not a text answer)
           ↓
Your code extracts the tool name and arguments
           ↓
Your code runs the actual function
           ↓
Your code sends the result back to Claude
           ↓
Claude uses the result to form its final answer
           ↓
Repeat if Claude needs another tool
```

### Defining a Tool

**What is a tool definition?**
A JSON object that describes a function to Claude: its name, what it does (description), and what arguments it takes (input schema). Claude never sees your actual code — only the description and schema.

```python
tools = [
    {
        "name": "get_weather",
        "description": "Get the current weather for a given city. Returns temperature in Celsius and weather conditions.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "The name of the city, e.g. 'London'"
                }
            },
            "required": ["city"]
        }
    }
]
```

**Why the description matters:**
Claude reads the description to decide whether to use the tool. A vague description leads to Claude using tools at the wrong time or not at all. Be specific about what the tool returns and when to use it.

### Handling a Tool Call

```python
response = client.messages.create(
    model="claude-sonnet-4-6",
    tools=tools,
    messages=[{"role": "user", "content": "What's the weather in Tokyo?"}]
)

# Claude responded with a tool_use block, not text
for block in response.content:
    if block.type == "tool_use":
        # 1. Extract what Claude wants to call
        tool_name = block.name          # "get_weather"
        tool_input = block.input        # {"city": "Tokyo"}
        tool_use_id = block.id

        # 2. Run your actual function
        result = get_weather(city=tool_input["city"])

        # 3. Send the result back to Claude
        messages.append({"role": "assistant", "content": response.content})
        messages.append({
            "role": "user",
            "content": [{
                "type": "tool_result",
                "tool_use_id": tool_use_id,
                "content": str(result)
            }]
        })
        # 4. Call the API again so Claude can form the final answer
```

### Multi-Turn Tool Loop

```python
# Keep looping until Claude stops calling tools
while response.stop_reason == "tool_use":
    # handle tool calls (as above)
    response = client.messages.create(...)

# Now response.stop_reason == "end_turn" — Claude has its final answer
print(response.content[0].text)
```

---

## Module 6 — RAG (Retrieval-Augmented Generation)

### What is RAG?
RAG is a technique that gives Claude the ability to search through your own documents before answering. Instead of relying only on its training data, Claude retrieves relevant information from your knowledge base and uses it to answer.

### Why use RAG?
Claude's training data has a cutoff date and doesn't include your private documents. RAG solves both: Claude can answer questions about your internal wiki, product documentation, customer data, or any custom knowledge base.

### The RAG Flow

```
User asks a question
          ↓
Embed the question into a vector
          ↓
Search your document index for similar vectors
          ↓
Retrieve the top-K most relevant chunks
          ↓
Insert those chunks into Claude's prompt as context
          ↓
Claude answers using the retrieved context
```

### Text Chunking

**What is chunking?**
Breaking your documents into smaller pieces so they can be individually stored and retrieved. You can't put an entire 200-page manual into one search result.

**Why chunk size matters:**
- Too small: chunks lose context (a sentence without its paragraph is confusing)
- Too large: you retrieve irrelevant content alongside the relevant part

**Common strategies:**

| Strategy | How | Best For |
|----------|-----|---------|
| Fixed-size | Split every 400 tokens | Simple, fast to implement |
| Sentence/paragraph | Split on `.` or `\n\n` | Preserves natural meaning |
| Semantic | Split on topic changes | Highest quality, most complex |

**Practical rule:** 300–500 tokens per chunk, with ~15% overlap between adjacent chunks to avoid splitting mid-thought.

### Text Embeddings

**What are embeddings?**
A way to convert text into a list of numbers (a vector) that captures semantic meaning. Similar meaning = vectors that are mathematically close together.

**Why use embeddings?**
They enable *semantic search* — finding documents that mean the same thing even if they use different words. Keyword search would miss `"car"` when you search for `"automobile"`.

### BM25 Lexical Search

**What is it?**
A keyword-based ranking algorithm (the kind used by traditional search engines).

**Why use it alongside embeddings?**
Embeddings are great for meaning but sometimes miss exact matches (product codes, names, technical terms). Combining BM25 + embeddings (hybrid search) gives the best results.

---

## Module 7 — Features of Claude

### Extended Thinking

**What is it?**
An optional mode where Claude thinks through a problem in a private scratchpad before responding. The thinking is not shown in the final answer unless you ask for it.

**Why use it?**
For hard problems — complex math, multi-step logic, ambiguous decisions — thinking before answering dramatically improves accuracy. Use it when you need Claude's best reasoning, and cost/speed are secondary.

```python
response = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=16000,
    thinking={"type": "enabled", "budget_tokens": 10000},
    messages=[{"role": "user", "content": "Solve this logic puzzle: ..."}]
)
```

---

### Prompt Caching

**What is prompt caching?**
A feature that lets you save (cache) a portion of your prompt on Anthropic's servers so you don't have to send the same content on every API call.

**Why does this matter?**
If your prompt includes a large system prompt, a long document, or example data that doesn't change between requests, you're paying to process that same content every single time. Caching it means you only pay to process it once, saving both cost and latency.

**How it works:**
1. First request: Anthropic processes the content and caches it (costs slightly more)
2. Subsequent requests within 5 minutes: Anthropic reads from cache (costs much less, faster)

**The rule:** Put everything that stays the same first (system prompt, documents, examples), and put the dynamic part (user query) last.

```python
response = client.messages.create(
    model="claude-sonnet-4-6",
    system=[
        {
            "type": "text",
            "text": "You are a helpful assistant. [... 5,000 tokens of context ...]",
            "cache_control": {"type": "ephemeral"}  # cache this block
        }
    ],
    messages=[{"role": "user", "content": user_query}]  # only this changes
)
```

---

## Module 8 — Agents and Workflows

### What are Agents and Workflows?

**Workflow:** You define the exact sequence of steps. Claude is one component in your pre-built pipeline. You control what happens at each step.

**Agent:** Claude decides what steps to take, in what order, using what tools — all on its own. You give it a goal; it figures out how to achieve it.

### Why does the distinction matter?
Workflows are predictable and auditable — you know exactly what will run. Agents are flexible and powerful but harder to predict. Use the simplest approach that solves your problem.

| | Workflow | Agent |
|-|----------|-------|
| Who decides the steps? | You (the developer) | Claude |
| Predictability | High | Lower |
| Best for | Known, repeatable tasks | Open-ended tasks |
| Risk | Low | Higher (can get stuck or go off-track) |

---

### Workflow Pattern 1: Chaining

**What:** The output of one step becomes the input of the next.

**Why use it:** When a complex task can be broken into a sequence of simpler, focused subtasks.

```
Raw article → [Summarizer] → Summary → [Translator] → Translated summary
```

---

### Workflow Pattern 2: Parallelization

**What:** Multiple independent tasks run at the same time, then results are combined.

**Why use it:** When subtasks don't depend on each other, running them in parallel is much faster.

```
User query → [Research agent]  ─┐
           → [Analysis agent]  ─┤→ [Synthesizer] → Final answer
           → [Writing agent]   ─┘
```

---

### Workflow Pattern 3: Routing

**What:** A classifier model reads the input and directs it to the most appropriate specialist agent.

**Why use it:** When different types of inputs need completely different handling, and you don't want one bloated agent trying to handle everything.

```
User message → [Classifier] → "billing question"  → Billing Agent
                            → "technical issue"   → Tech Support Agent
                            → "feature request"   → Product Agent
```

---

### The Agent Loop

```python
messages = [{"role": "user", "content": "Research and summarize the latest AI news"}]

while True:
    response = client.messages.create(
        model="claude-sonnet-4-6",
        tools=tools,
        messages=messages
    )

    if response.stop_reason == "end_turn":
        # Agent is done — print final answer
        print(response.content[0].text)
        break

    # Agent called a tool — handle it and loop again
    for block in response.content:
        if block.type == "tool_use":
            result = run_tool(block.name, block.input)
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": block.id, "content": result}
            ]})
```

---

## Key Takeaways

1. **API vs Chat:** The API makes Claude a programmable component — you control everything
2. **System prompts** define Claude's role and rules — always use one in production
3. **Evals** are essential — don't ship a prompt you've only tested on 2 examples
4. **XML tags** are the most reliable way to structure complex prompts
5. **Tool use is a loop** — Claude asks, you run, you return, repeat until `end_turn`
6. **RAG** = chunk your docs → embed them → retrieve relevant ones → inject into prompt
7. **Prompt caching** is a free performance win — put static content first, mark it cacheable
8. **Workflows vs agents:** Start with a workflow; only use an agent when the task is genuinely unpredictable
