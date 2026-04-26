# Course 3: Introduction to Model Context Protocol (MCP)

**What is this course?**
This course teaches you how to connect Claude to external systems — databases, APIs, files, internal tools — using a standard protocol called MCP.

**Why does this course exist?**
Claude out of the box only knows what's in its training data. It can't read your database, call your APIs, or access your files. Normally, developers built one-off custom integrations for each connection. MCP replaces all of that with a single standard — one way to connect Claude to anything.

**What you'll be able to do after this course:**
- Build MCP servers that expose tools, data, and templates to Claude
- Connect Claude (as an MCP client) to those servers
- Give Claude real-time access to your databases, APIs, and files
- Test your servers with the MCP Inspector before connecting to Claude

---

## The Big Picture

Before diving into specifics, understand the overall architecture:

```
┌──────────────────────────────────────────────────────────────────┐
│                                                                  │
│  ┌─────────────┐          MCP Protocol          ┌────────────┐  │
│  │   Claude    │  ◄──────────────────────────►  │ MCP Server │  │
│  │  (Client)   │                                │            │  │
│  └─────────────┘                                │ exposes:   │  │
│                                                 │ - Tools    │  │
│                                                 │ - Resources│  │
│                                                 │ - Prompts  │  │
│                                                 └─────┬──────┘  │
│                                                       │         │
│                                          connects to: │         │
│                                    ┌──────────────────┤         │
│                                    │         │        │         │
│                               Database    External   Files      │
│                                           APIs                  │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

**The key idea:** Claude speaks MCP on the client side. Your server speaks MCP on the other side. Anything your server exposes, Claude can now use — without any custom integration code in Claude's side.

---

## Module 1 — Introduction to MCP

### What is MCP?

**MCP (Model Context Protocol)** is an open standard created by Anthropic that defines how AI models communicate with external tools and data sources. It's language-agnostic and transport-agnostic — any programming language, any communication channel.

### Why Was MCP Created?

Before MCP, every tool integration required:
- Custom code on the AI side to call the tool
- Custom parsing of results
- No standard for error handling
- No reusability — a tool built for one AI couldn't be used by another

MCP solves this by defining a universal language for AI ↔ tool communication:

| Before MCP | With MCP |
|-----------|---------|
| Custom integration per tool | One protocol works for all tools |
| Tied to one AI model | Any MCP-compatible AI can use your server |
| Different error handling everywhere | Standardized error handling |
| Can't share tools between teams | Build once, share with anyone |

### The Three Core Primitives

Everything in MCP is built around three concepts. Learn these — they come up everywhere:

---

#### Primitive 1: Tools

**What are Tools?**
Functions that Claude can call to take actions or get dynamic data. Tools have side effects — they can write to a database, send an email, call an API.

**Why use Tools?**
When Claude needs to DO something in the world — not just know something.

**Examples:** search the web, query a database, create a file, send a message

---

#### Primitive 2: Resources

**What are Resources?**
Read-only data that Claude can browse and read. Think of resources like files Claude can open — they have a URI (like a URL) and content.

**Why use Resources?**
When Claude needs to READ something — reference data, documentation, configuration, database records — without executing code.

**Examples:** README files, database schemas, configuration docs, API documentation

---

#### Primitive 3: Prompts

**What are Prompts?**
Pre-built message templates with arguments that a user or application can invoke to get a ready-to-use prompt sent to Claude.

**Why use Prompts?**
When you have common, parameterized request patterns that users repeat often. Instead of typing the full prompt each time, they invoke the template with just the variable parts.

**Examples:** "Summarize this document in style X", "Generate a test for function Y", "Create a PR description for change Z"

---

### MCP Clients

**What is an MCP Client?**
Any application that connects to MCP servers and makes Claude (or another AI) available to use those servers' tools, resources, and prompts.

**Examples of MCP clients:**
- Claude Desktop (the desktop app)
- Claude Code (the terminal agent)
- Your own custom application (using the MCP client SDK)

One client can connect to multiple servers at the same time.

---

## Module 2 — Building Your First MCP Server

### What is an MCP Server?
A process (program) that runs alongside your application, listens for MCP requests, and responds with tools, resources, or prompts. It's the bridge between Claude and your backend systems.

### Setup

```bash
# Install the MCP Python SDK
pip install mcp

# Or with uv (recommended for Python projects)
uv add mcp
```

### The Minimal Server Structure

```python
from mcp.server import Server
from mcp.server.stdio import stdio_server
import mcp.types as types
import asyncio

# 1. Create the server with a name
app = Server("my-first-server")

# 2. Declare what tools are available
@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="add_numbers",
            description="Add two numbers and return the result",
            inputSchema={
                "type": "object",
                "properties": {
                    "a": {"type": "number", "description": "First number"},
                    "b": {"type": "number", "description": "Second number"}
                },
                "required": ["a", "b"]
            }
        )
    ]

# 3. Handle tool calls
@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    if name == "add_numbers":
        result = arguments["a"] + arguments["b"]
        return [types.TextContent(type="text", text=str(result))]

# 4. Start the server
async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
```

**What each part does:**
- `Server("name")` — creates the server and gives it an identity
- `@app.list_tools()` — tells Claude what tools exist and what arguments they take
- `@app.call_tool()` — the function that actually runs when Claude calls a tool
- `stdio_server` — handles communication over standard input/output (for local use)

---

### Writing Good Tool Definitions

**Why the description matters:**
Claude reads the `description` to decide whether and when to use a tool. A poor description leads to Claude calling tools at the wrong time or not at all.

```python
# Poor description — Claude doesn't know when to use this
types.Tool(
    name="db_query",
    description="Query the database",
    ...
)

# Good description — Claude knows exactly what this does and when to use it
types.Tool(
    name="search_customers",
    description="Search the customer database by name, email, or customer ID. Returns customer profile including subscription status, join date, and contact info.",
    ...
)
```

**Input schema tips:**
- Mark only truly required fields as `"required"`
- Add a `"description"` to each property — Claude reads these too
- Use `"default"` values for optional parameters

```python
inputSchema={
    "type": "object",
    "properties": {
        "query": {
            "type": "string",
            "description": "Search term — can be customer name, email, or ID"
        },
        "max_results": {
            "type": "integer",
            "description": "Maximum number of results to return",
            "default": 10
        }
    },
    "required": ["query"]   # only query is required; max_results has a default
}
```

---

### The MCP Inspector

**What is the MCP Inspector?**
A browser-based debugging tool that lets you manually test your MCP server — call its tools, browse its resources, and test its prompts — without needing to connect Claude.

**Why use it?**
You should always test your server with the Inspector before connecting Claude. It shows you exactly what Claude will see and lets you catch errors early.

```bash
# Start your server in development mode with the Inspector
mcp dev server.py

# Opens a browser UI at http://localhost:5173
```

In the Inspector you can:
- See all available tools, resources, and prompts
- Call any tool with custom arguments and see the response
- Check that error handling works
- Verify the JSON schemas are correct

---

## Module 3 — Connecting with MCP Clients

### What is an MCP Client (in code)?
The client is the code that connects to an MCP server and makes its tools/resources/prompts available. You write client code when building a custom application (not using Claude Desktop or Claude Code).

### Implementing a Client

```python
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Define how to start the server
server_params = StdioServerParameters(
    command="python",
    args=["server.py"]
)

async def run():
    # Connect to the server
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()

            # Discover available tools
            tools = await session.list_tools()
            print("Available tools:", [t.name for t in tools.tools])

            # Call a tool
            result = await session.call_tool("add_numbers", {"a": 5, "b": 3})
            print("Result:", result.content[0].text)  # "8"
```

---

### Resources — Deep Dive

**What is a Resource in practice?**
A piece of data your server exposes with a unique URI. Think of it like a file system — each resource has an address (URI) and content.

**Why expose data as Resources instead of Tools?**
Resources are for reading stable data that doesn't change based on the request (documentation, schemas, configs). Tools are for dynamic operations or actions.

#### Defining Resources on the Server

```python
@app.list_resources()
async def list_resources() -> list[types.Resource]:
    return [
        types.Resource(
            uri="docs://api-reference",
            name="API Reference",
            description="Complete API reference documentation",
            mimeType="text/markdown"
        ),
        types.Resource(
            uri="schema://database",
            name="Database Schema",
            description="Current database table definitions",
            mimeType="application/json"
        )
    ]

@app.read_resource()
async def read_resource(uri: str) -> str:
    if uri == "docs://api-reference":
        with open("docs/api-reference.md") as f:
            return f.read()
    elif uri == "schema://database":
        return get_database_schema_as_json()
```

#### Reading Resources from the Client

```python
# List what resources exist
resources = await session.list_resources()

# Read a specific resource by URI
content = await session.read_resource("docs://api-reference")
print(content.contents[0].text)
```

---

### Prompts — Deep Dive

**What is a Prompt (MCP) in practice?**
A prompt template with named arguments. When invoked, it produces a ready-to-use message for Claude. The server fills in the template with the provided arguments.

**Why use MCP Prompts?**
To standardize common AI interactions. Instead of every developer on your team writing their own variation of "summarize this document", you create one canonical prompt that everyone uses.

#### Defining Prompts on the Server

```python
@app.list_prompts()
async def list_prompts() -> list[types.Prompt]:
    return [
        types.Prompt(
            name="summarize_document",
            description="Summarize a document in the specified style",
            arguments=[
                types.PromptArgument(
                    name="document_uri",
                    description="The URI of the resource to summarize",
                    required=True
                ),
                types.PromptArgument(
                    name="style",
                    description="Summary style: 'brief' (3 sentences), 'detailed' (full), or 'bullets'",
                    required=False
                )
            ]
        )
    ]

@app.get_prompt()
async def get_prompt(name: str, arguments: dict) -> types.GetPromptResult:
    if name == "summarize_document":
        # Load the document content
        doc = await read_resource(arguments["document_uri"])
        style = arguments.get("style", "brief")

        # Build the filled-in prompt message
        return types.GetPromptResult(
            messages=[
                types.PromptMessage(
                    role="user",
                    content=types.TextContent(
                        type="text",
                        text=f"Please provide a {style} summary of the following document:\n\n{doc}"
                    )
                )
            ]
        )
```

#### Using Prompts from the Client

```python
# Get the filled-in prompt
prompt_result = await session.get_prompt(
    "summarize_document",
    {"document_uri": "docs://api-reference", "style": "bullets"}
)

# prompt_result.messages is ready to pass directly to Claude
response = anthropic_client.messages.create(
    model="claude-sonnet-4-6",
    messages=[{"role": m.role, "content": m.content.text} for m in prompt_result.messages]
)
```

---

## Module 4 — Connecting Your Server to Claude

### Registering with Claude Desktop

Claude Desktop reads its MCP server configuration from a JSON file:

```json
// Windows: %APPDATA%\Claude\claude_desktop_config.json
// macOS:   ~/Library/Application Support/Claude/claude_desktop_config.json

{
    "mcpServers": {
        "my-server": {
            "command": "python",
            "args": ["C:/path/to/server.py"]
        },
        "another-server": {
            "command": "node",
            "args": ["C:/path/to/server.js"]
        }
    }
}
```

Restart Claude Desktop after editing this file.

### Registering with Claude Code

```bash
# Add a local server
claude mcp add my-server -- python /path/to/server.py

# Add a remote server (over SSE transport)
claude mcp add remote-server --transport sse https://tools.example.com/mcp

# List registered servers
claude mcp list

# Remove a server
claude mcp remove my-server
```

---

### Transport Mechanisms

**What is a transport?**
The communication channel between the MCP client and server.

| Transport | What It Is | Use When |
|-----------|-----------|---------|
| **stdio** | Communication over standard input/output | Local development, desktop apps |
| **SSE** (Server-Sent Events) | HTTP-based, server pushes to client | Remote servers, production deployments |
| **WebSocket** | Bidirectional real-time connection | Advanced streaming use cases |

**Start with stdio** (it's what the course examples use). Move to SSE when you need to deploy a server that remote clients can connect to.

---

## Architecture Patterns

### Pattern: Database Access Server

**Scenario:** Let Claude query your application database to answer questions about your data.

```python
# Tool: query_database (Claude sends SQL, gets results)
# Resource: schema://tables (Claude reads the DB schema to write correct SQL)
# Prompt: analyze_data (template for data analysis requests)

@app.call_tool()
async def call_tool(name, args):
    if name == "query_database":
        # Only allow SELECT statements for safety
        if not args["sql"].strip().upper().startswith("SELECT"):
            return [types.TextContent(type="text", text="Error: Only SELECT queries are allowed")]
        results = db.execute(args["sql"]).fetchall()
        return [types.TextContent(type="text", text=json.dumps(results))]
```

### Pattern: Document Management Server

**Scenario:** Let Claude create, read, update, and delete documents in your system.

```python
# Tools: create_doc, update_doc, delete_doc
# Resources: docs://list (browse all docs), docs://{id} (read one doc)
# Prompt: draft_document (template for creating new docs with consistent structure)
```

### Pattern: External API Proxy Server

**Scenario:** Let Claude call a third-party API that you don't want to expose credentials for.

```python
# Your server holds the API keys
# Claude calls your MCP tool
# Your server makes the authenticated external API call
# Your server returns results to Claude
# Claude never sees your API credentials
```

---

## Quick Reference

```python
# Minimal MCP server
app = Server("name")

@app.list_tools()    async def list_tools()           → list[Tool]
@app.call_tool()     async def call_tool(name, args)  → list[TextContent]
@app.list_resources() async def list_resources()      → list[Resource]
@app.read_resource() async def read_resource(uri)     → str
@app.list_prompts()  async def list_prompts()         → list[Prompt]
@app.get_prompt()    async def get_prompt(name, args) → GetPromptResult

# Register with Claude Code
claude mcp add server-name -- python server.py

# Test with MCP Inspector
mcp dev server.py
```

---

## Key Takeaways

1. **MCP = a standard** for connecting Claude to external systems — build once, works everywhere
2. **Three primitives:** Tools (do), Resources (read), Prompts (templates) — each has a specific purpose
3. **Tools have side effects** (write, call APIs, execute code); **Resources are read-only** (reference data)
4. **Prompts are reusable templates** — standardize common AI interactions across your team
5. **Always test with the MCP Inspector** before connecting to Claude
6. **stdio for local**, SSE for remote — start simple and upgrade when needed
7. **Your server holds credentials** — Claude never needs to see your API keys or DB passwords
