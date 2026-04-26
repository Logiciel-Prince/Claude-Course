"""
MCP Lesson 2: MCP Server with Resources
========================================
Resources are read-only data that Claude can browse and read — like files
Claude can open. They're different from tools because they don't execute code
or have side effects.

Use resources for: documentation, database schemas, configuration, static data.
Use tools for: dynamic lookups, API calls, anything that changes or has side effects.

HOW TO RUN:
  mcp dev 02_server_with_resources.py
"""

from mcp.server import Server
from mcp.server.stdio import stdio_server
import mcp.types as types
import asyncio
import json


# ─── STEP 1: In-Memory Document Store ────────────────────────────────────────
# In a real app this would be a database or file system.
# We store documents here for Claude to browse and read.

DOCUMENTS = {
    "getting-started": {
        "id": "getting-started",
        "title": "Getting Started Guide",
        "content": """# Getting Started with Acme SDK

## Installation
Install the Acme SDK using pip:
    pip install acme-sdk

## Quick Start
1. Import the client: from acme import Client
2. Initialize with your API key: client = Client(api_key="your-key")
3. Make your first call: result = client.process("Hello!")

## Configuration
Set ACME_API_KEY as an environment variable to avoid passing it in code.
See the Configuration Reference for all available options."""
    },
    "api-reference": {
        "id": "api-reference",
        "title": "API Reference",
        "content": """# API Reference

## Client.process(text, model="default", max_tokens=512)
Process text and return a response.

Parameters:
- text (str): Input text to process
- model (str): Model to use. Options: "fast", "default", "powerful"
- max_tokens (int): Maximum response length in tokens

Returns: ProcessResponse object with .text and .usage attributes

## Client.batch(texts: list[str])
Process multiple texts in one API call. More efficient than multiple process() calls.

Returns: list[ProcessResponse]"""
    },
    "troubleshooting": {
        "id": "troubleshooting",
        "title": "Troubleshooting Guide",
        "content": """# Troubleshooting

## Common Errors

### AuthenticationError
Your API key is missing or invalid.
Solution: Check ACME_API_KEY environment variable.

### RateLimitError
You've exceeded your request quota.
Solution: Add a retry with exponential backoff, or upgrade your plan.

### TimeoutError
The request took longer than 30 seconds.
Solution: Try a shorter input or use the 'fast' model.

## Still stuck?
Contact support@acme.com with your request ID for help."""
    }
}


# ─── STEP 2: Create Server ───────────────────────────────────────────────────

app = Server("document-server")


# ─── STEP 3: Define a Tool (search) ──────────────────────────────────────────
# Tools are for dynamic, executable operations — like searching.

@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="search_documents",
            description="Search through all documents by keyword. Returns matching document titles and IDs.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Keyword or phrase to search for"
                    }
                },
                "required": ["query"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    if name == "search_documents":
        query = arguments["query"].lower()
        matches = []
        for doc_id, doc in DOCUMENTS.items():
            if query in doc["title"].lower() or query in doc["content"].lower():
                matches.append(f"- {doc['title']} (id: {doc_id})")

        if matches:
            result = f"Found {len(matches)} matching document(s):\n" + "\n".join(matches)
        else:
            result = f"No documents found for '{query}'"

        return [types.TextContent(type="text", text=result)]


# ─── STEP 4: Declare Resources ────────────────────────────────────────────────
# list_resources() exposes each document as a browseable resource with a URI.
# URIs follow a scheme://path format — you define the scheme.

@app.list_resources()
async def list_resources() -> list[types.Resource]:
    resources = []
    for doc_id, doc in DOCUMENTS.items():
        resources.append(types.Resource(
            uri=f"docs://{doc_id}",       # unique identifier for this resource
            name=doc["title"],
            description=f"Documentation: {doc['title']}",
            mimeType="text/markdown"
        ))
    return resources


# ─── STEP 5: Handle Resource Reads ───────────────────────────────────────────
# read_resource() is called when Claude (or a client) wants to read a resource.
# Return the content as a string.

@app.read_resource()
async def read_resource(uri: str) -> str:
    # Extract the document ID from the URI: "docs://getting-started" → "getting-started"
    doc_id = uri.replace("docs://", "")

    if doc_id in DOCUMENTS:
        return DOCUMENTS[doc_id]["content"]
    else:
        raise ValueError(f"Resource not found: {uri}")


# ─── STEP 6: Start Server ────────────────────────────────────────────────────

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
