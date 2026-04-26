"""
MCP Lesson 1: Building Your First MCP Server
============================================
This file creates a minimal MCP server with two tools.

HOW TO RUN:
  Test with MCP Inspector: mcp dev 01_basic_mcp_server.py
  Add to Claude Desktop config and restart Claude Desktop.

INSTALL:  pip install mcp
"""

# ─── STEP 1: Imports ───────────────────────────────────────────────────────────
# The MCP Python SDK provides Server, types, and transport utilities.

from mcp.server import Server
from mcp.server.stdio import stdio_server
import mcp.types as types
import asyncio
from datetime import datetime


# ─── STEP 2: Create the Server ────────────────────────────────────────────────
# Every MCP server needs a name. This is what shows up in Claude's tool list.

app = Server("basic-tools-server")


# ─── STEP 3: Declare Available Tools ─────────────────────────────────────────
# list_tools() tells Claude what tools exist and what arguments they accept.
# Claude reads the description to decide when to call each tool — write it well.

@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="calculate",
            description=(
                "Perform arithmetic calculations. Use this for any math — "
                "addition, subtraction, multiplication, division, or exponentiation. "
                "Returns the exact numeric result."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "A valid Python arithmetic expression, e.g. '(100 + 200) * 3'"
                    }
                },
                "required": ["expression"]
            }
        ),
        types.Tool(
            name="get_current_datetime",
            description=(
                "Get the current date and time. Use this when the user asks "
                "what time or date it is."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "format": {
                        "type": "string",
                        "description": "Output format: 'full', 'date_only', or 'time_only'",
                        "default": "full"
                    }
                },
                "required": []
            }
        )
    ]


# ─── STEP 4: Handle Tool Calls ────────────────────────────────────────────────
# call_tool() is the function that actually runs when Claude calls a tool.
# It receives the tool name and arguments, runs the logic, and returns a result.

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:

    if name == "calculate":
        try:
            expression = arguments["expression"]
            result = eval(expression)  # safe for arithmetic expressions
            return [types.TextContent(
                type="text",
                text=f"Result: {result}"
            )]
        except Exception as e:
            return [types.TextContent(type="text", text=f"Error: {e}")]

    elif name == "get_current_datetime":
        fmt = arguments.get("format", "full")
        now = datetime.now()

        if fmt == "date_only":
            result = now.strftime("%Y-%m-%d")
        elif fmt == "time_only":
            result = now.strftime("%H:%M:%S")
        else:
            result = now.strftime("%Y-%m-%d %H:%M:%S")

        return [types.TextContent(type="text", text=result)]

    else:
        return [types.TextContent(type="text", text=f"Unknown tool: {name}")]


# ─── STEP 5: Start the Server ─────────────────────────────────────────────────
# stdio_server handles communication over standard input/output.
# This is the standard transport for local MCP servers.

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
