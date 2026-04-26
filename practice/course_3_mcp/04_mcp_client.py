"""
MCP Lesson 4: Writing an MCP Client
=====================================
An MCP client connects to an MCP server, discovers its capabilities,
and calls tools/resources/prompts programmatically.

You write client code when building a custom app that uses MCP servers
(instead of using Claude Desktop or Claude Code as the client).

HOW TO RUN:
  Make sure 01_basic_mcp_server.py is in the same folder.
  python 04_mcp_client.py

INSTALL: pip install mcp anthropic python-dotenv
"""

# ─── STEP 1: Imports ───────────────────────────────────────────────────────────

import asyncio
import os
from dotenv import load_dotenv

import anthropic
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()


# ─── STEP 2: Define Server Connection Parameters ─────────────────────────────
# StdioServerParameters tells the client how to start the server process.
# For remote servers, you'd use SSE transport instead.

SERVER_PARAMS = StdioServerParameters(
    command="python",
    args=["01_basic_mcp_server.py"]  # path to your MCP server script
)


# ─── STEP 3: Connect and Discover Capabilities ───────────────────────────────

async def explore_server():
    """Connect to the server and print everything it offers."""
    async with stdio_client(SERVER_PARAMS) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()
            print("Connected to server successfully!\n")

            # Discover tools
            tools_response = await session.list_tools()
            print(f"Available tools ({len(tools_response.tools)}):")
            for tool in tools_response.tools:
                print(f"  - {tool.name}: {tool.description[:80]}...")

            print()

            # Discover resources (if server has them)
            try:
                resources_response = await session.list_resources()
                print(f"Available resources ({len(resources_response.resources)}):")
                for resource in resources_response.resources:
                    print(f"  - {resource.uri}: {resource.name}")
            except Exception:
                print("No resources available on this server.")

            print()

            # Discover prompts (if server has them)
            try:
                prompts_response = await session.list_prompts()
                print(f"Available prompts ({len(prompts_response.prompts)}):")
                for prompt in prompts_response.prompts:
                    print(f"  - {prompt.name}: {prompt.description}")
            except Exception:
                print("No prompts available on this server.")


# ─── STEP 4: Call a Tool ─────────────────────────────────────────────────────

async def call_tool_example():
    """Demonstrate calling a tool through the MCP client."""
    async with stdio_client(SERVER_PARAMS) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Call the calculate tool
            print("Calling 'calculate' tool with expression '(100 + 200) * 3':")
            result = await session.call_tool(
                "calculate",
                {"expression": "(100 + 200) * 3"}
            )
            print(f"  Result: {result.content[0].text}")

            # Call get_current_datetime
            print("\nCalling 'get_current_datetime' tool:")
            result = await session.call_tool(
                "get_current_datetime",
                {"format": "full"}
            )
            print(f"  Result: {result.content[0].text}")

            # Call with date_only format
            result = await session.call_tool(
                "get_current_datetime",
                {"format": "date_only"}
            )
            print(f"  Date only: {result.content[0].text}")


# ─── STEP 5: Use MCP Tools With Claude ───────────────────────────────────────
# The real power: connect the MCP server's tools to Claude's tool use system.

async def claude_with_mcp_tools(user_question: str):
    """Use Claude with tools sourced from an MCP server."""
    anthropic_client = anthropic.Anthropic()

    async with stdio_client(SERVER_PARAMS) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Step 1: Get the tools from the MCP server
            tools_response = await session.list_tools()

            # Step 2: Convert MCP tool format to Anthropic tool format
            claude_tools = []
            for tool in tools_response.tools:
                claude_tools.append({
                    "name": tool.name,
                    "description": tool.description,
                    "input_schema": tool.inputSchema
                })

            # Step 3: Send question to Claude with MCP tools available
            messages = [{"role": "user", "content": user_question}]

            while True:
                response = anthropic_client.messages.create(
                    model="claude-sonnet-4-6",
                    max_tokens=512,
                    tools=claude_tools,
                    messages=messages
                )

                if response.stop_reason == "end_turn":
                    return response.content[0].text

                if response.stop_reason == "tool_use":
                    messages.append({"role": "assistant", "content": response.content})
                    tool_results = []

                    for block in response.content:
                        if block.type == "tool_use":
                            # Step 4: Route tool calls to the MCP server
                            mcp_result = await session.call_tool(block.name, block.input)
                            result_text = mcp_result.content[0].text
                            print(f"  [MCP Tool] {block.name}({block.input}) → {result_text}")

                            tool_results.append({
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": result_text
                            })

                    messages.append({"role": "user", "content": tool_results})


# ─── STEP 6: Run All Examples ────────────────────────────────────────────────

async def main():
    print("=" * 60)
    print("EXAMPLE 1: Explore server capabilities")
    print("=" * 60)
    await explore_server()

    print("\n" + "=" * 60)
    print("EXAMPLE 2: Call tools directly")
    print("=" * 60)
    await call_tool_example()

    print("\n" + "=" * 60)
    print("EXAMPLE 3: Claude using MCP tools")
    print("=" * 60)
    answer = await claude_with_mcp_tools(
        "What is today's date, and what is 1234 * 5678?"
    )
    print(f"\nClaude's answer: {answer}")


if __name__ == "__main__":
    asyncio.run(main())
