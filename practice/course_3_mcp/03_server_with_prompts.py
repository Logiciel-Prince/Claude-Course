"""
MCP Lesson 3: MCP Server with Prompts
======================================
Prompts are reusable message templates with arguments. When invoked, they produce
a ready-to-use message for Claude.

Use prompts for: standardizing common AI interactions across your team,
so everyone uses the same well-crafted prompt instead of writing their own.

HOW TO RUN:
  mcp dev 03_server_with_prompts.py
"""

from mcp.server import Server
from mcp.server.stdio import stdio_server
import mcp.types as types
import asyncio


# ─── STEP 1: Document Store (reused from lesson 2) ───────────────────────────

DOCUMENTS = {
    "getting-started": {
        "title": "Getting Started Guide",
        "content": "# Getting Started\n\nInstall: pip install acme-sdk\n\nQuick start: from acme import Client; client = Client(api_key='your-key')"
    },
    "api-reference": {
        "title": "API Reference",
        "content": "# API Reference\n\n## Client.process(text)\nProcess text and return a response.\n\n## Client.batch(texts)\nProcess multiple texts efficiently."
    }
}


# ─── STEP 2: Create Server ───────────────────────────────────────────────────

app = Server("prompt-server")


# ─── STEP 3: Tools (same as before) ──────────────────────────────────────────

@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="get_document",
            description="Get the full content of a document by its ID.",
            inputSchema={
                "type": "object",
                "properties": {
                    "doc_id": {
                        "type": "string",
                        "description": "Document ID. Options: getting-started, api-reference"
                    }
                },
                "required": ["doc_id"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    if name == "get_document":
        doc_id = arguments["doc_id"]
        if doc_id in DOCUMENTS:
            doc = DOCUMENTS[doc_id]
            return [types.TextContent(type="text", text=f"# {doc['title']}\n\n{doc['content']}")]
        return [types.TextContent(type="text", text=f"Document '{doc_id}' not found")]


# ─── STEP 4: Resources ───────────────────────────────────────────────────────

@app.list_resources()
async def list_resources() -> list[types.Resource]:
    return [
        types.Resource(
            uri=f"docs://{doc_id}",
            name=doc["title"],
            mimeType="text/markdown"
        )
        for doc_id, doc in DOCUMENTS.items()
    ]


@app.read_resource()
async def read_resource(uri: str) -> str:
    doc_id = uri.replace("docs://", "")
    if doc_id in DOCUMENTS:
        return DOCUMENTS[doc_id]["content"]
    raise ValueError(f"Resource not found: {uri}")


# ─── STEP 5: Declare Prompts ──────────────────────────────────────────────────
# list_prompts() tells clients what prompt templates are available.
# Each prompt has a name, description, and a list of arguments.

@app.list_prompts()
async def list_prompts() -> list[types.Prompt]:
    return [
        types.Prompt(
            name="summarize_document",
            description="Summarize a document from the knowledge base in a chosen style",
            arguments=[
                types.PromptArgument(
                    name="doc_id",
                    description="ID of the document to summarize (e.g. 'getting-started')",
                    required=True
                ),
                types.PromptArgument(
                    name="style",
                    description="Summary style: 'brief' (2 sentences), 'detailed' (full), or 'bullets' (bullet points)",
                    required=False
                )
            ]
        ),
        types.Prompt(
            name="compare_documents",
            description="Compare two documents and highlight their differences",
            arguments=[
                types.PromptArgument(
                    name="doc_id_1",
                    description="First document ID",
                    required=True
                ),
                types.PromptArgument(
                    name="doc_id_2",
                    description="Second document ID",
                    required=True
                )
            ]
        )
    ]


# ─── STEP 6: Handle Prompt Requests ──────────────────────────────────────────
# get_prompt() builds the actual message array for a prompt template.
# The returned messages are ready to be passed directly to Claude.

@app.get_prompt()
async def get_prompt(name: str, arguments: dict) -> types.GetPromptResult:

    if name == "summarize_document":
        doc_id = arguments.get("doc_id", "getting-started")
        style = arguments.get("style", "brief")

        # Load the document content
        doc = DOCUMENTS.get(doc_id)
        if not doc:
            doc_content = f"Document '{doc_id}' not found."
        else:
            doc_content = f"# {doc['title']}\n\n{doc['content']}"

        # Style-specific instructions
        style_instructions = {
            "brief":    "Summarize in exactly 2 sentences.",
            "detailed": "Write a comprehensive summary covering all key points.",
            "bullets":  "Summarize as a bulleted list of key points (5-7 bullets)."
        }.get(style, "Summarize briefly.")

        return types.GetPromptResult(
            messages=[
                types.PromptMessage(
                    role="user",
                    content=types.TextContent(
                        type="text",
                        text=f"{style_instructions}\n\nDocument to summarize:\n\n{doc_content}"
                    )
                )
            ]
        )

    elif name == "compare_documents":
        doc_id_1 = arguments.get("doc_id_1")
        doc_id_2 = arguments.get("doc_id_2")

        doc1 = DOCUMENTS.get(doc_id_1, {"title": "Not found", "content": ""})
        doc2 = DOCUMENTS.get(doc_id_2, {"title": "Not found", "content": ""})

        return types.GetPromptResult(
            messages=[
                types.PromptMessage(
                    role="user",
                    content=types.TextContent(
                        type="text",
                        text=f"""Compare these two documents and highlight their key differences:

--- Document 1: {doc1['title']} ---
{doc1['content']}

--- Document 2: {doc2['title']} ---
{doc2['content']}

List the main differences as a structured comparison."""
                    )
                )
            ]
        )

    raise ValueError(f"Unknown prompt: {name}")


# ─── STEP 7: Start Server ────────────────────────────────────────────────────

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
