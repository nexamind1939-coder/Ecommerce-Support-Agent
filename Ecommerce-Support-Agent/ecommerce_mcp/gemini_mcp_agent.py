
import asyncio
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from fastmcp import Client


# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env")

MODEL = os.getenv(
    "DEEPSEEK_MODEL",
    "deepseek-flash"
)

API_KEY = os.getenv("DEEPSEEK_API_KEY")

BASE_URL = os.getenv(
    "DEEPSEEK_BASE_URL",
    "https://api.deepseek.com"
)

if not API_KEY:
    raise ValueError(
        "DEEPSEEK_API_KEY is missing from .env"
    )


# --------------------------------------------------
# DEEPSEEK CLIENT
# --------------------------------------------------

deepseek = OpenAI(
    api_key=API_KEY,
    base_url=BASE_URL,
    timeout=60.0
)


# --------------------------------------------------
# MCP SERVER CONFIGURATION
# --------------------------------------------------

MCP_SERVER = (
    PROJECT_ROOT
    / "ecommerce_mcp"
    / "server.py"
)


# --------------------------------------------------
# SYSTEM PROMPT
# --------------------------------------------------

SYSTEM_PROMPT = """
You are NexaShop's intelligent ecommerce support agent.

Available capabilities:

1. Order Support:
   Use lookup_order to retrieve actual order information.

2. Cart Management:
   Use add_to_cart to update the customer's shopping cart.

3. FAQ Support:
   Use search_faq to answer store policy and product questions.

Rules:
- Use MCP tools whenever relevant.
- Never invent order IDs, prices, delivery dates or policies.
- Never claim a cart update succeeded unless the tool confirms it.
- Use FAQ tool results as the source for store policies.
- Give clear, polite and concise responses.
- If information is unavailable, explain honestly.
"""


# --------------------------------------------------
# DEEPSEEK + MCP AGENT
# --------------------------------------------------

async def ask_ecommerce_agent(question: str) -> str:

    async with Client(MCP_SERVER) as mcp_client:

        print("[INFO] Connected to Ecommerce MCP server")

        # Discover MCP tools
        mcp_tools = await mcp_client.list_tools()

        print(
            f"[INFO] Discovered {len(mcp_tools)} MCP tools"
        )

        # Convert MCP tools into OpenAI-compatible format
        deepseek_tools = []

        for tool in mcp_tools:

            deepseek_tools.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.input_schema,
                },
            })

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": question
            }
        ]

        # Allow up to five tool-calling rounds
        for step in range(5):

            print(
                f"[INFO] DeepSeek step {step + 1}"
            )

            response = deepseek.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=deepseek_tools,
                tool_choice="auto",
                temperature=0.2,
            )

            assistant_message = response.choices[0].message

            # Return final response if no tools are requested
            if not assistant_message.tool_calls:

                return (
                    assistant_message.content
                    or "Sorry, I could not generate a response."
                )

            # Preserve the assistant tool-call message
            messages.append(
                assistant_message.model_dump(
                    exclude_none=True
                )
            )

            # Execute MCP tools
            for tool_call in assistant_message.tool_calls:

                tool_name = tool_call.function.name

                try:
                    arguments = json.loads(
                        tool_call.function.arguments or "{}"
                    )
                except json.JSONDecodeError:

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": "Invalid tool arguments."
                    })

                    continue

                print(
                    f"[MCP] Executing: {tool_name}"
                )

                try:

                    result = await mcp_client.call_tool(
                        tool_name,
                        arguments
                    )

                    if result.is_error:

                        tool_output = str(result)

                    else:

                        text_parts = [
                            block.text
                            for block in result.content
                            if hasattr(block, "text")
                        ]

                        tool_output = (
                            "\n".join(text_parts)
                            or str(result.data)
                        )

                except Exception as error:

                    print(
                        "[MCP ERROR]",
                        type(error).__name__
                    )

                    tool_output = (
                        "Tool execution failed: "
                        + type(error).__name__
                    )

                # Send MCP result back to DeepSeek
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_output,
                })

        return (
            "The agent reached its maximum tool-call limit. "
            "Please try a simpler question."
        )


# --------------------------------------------------
# COMMAND LINE INTERFACE
# --------------------------------------------------

async def main():

    print("=" * 55)
    print("       NEXASHOP ECOMMERCE SUPPORT AGENT")
    print("                DEEPSEEK + MCP")
    print("=" * 55)

    print(f"Model: {MODEL}")

    print("\nAvailable MCP tools:")
    print("- Order lookup")
    print("- Cart management")
    print("- FAQ search")
    print("- Human support escalation")

    print("\nType 'exit' to quit.")

    while True:

        question = input(
            "\nCustomer: "
        ).strip()

        if question.lower() in ["exit", "quit", "bye"]:

            print(
                "Thank you for using NexaShop Support!"
            )

            break

        if not question:

            print("Please enter a question.")
            continue

        try:

            answer = await ask_ecommerce_agent(question)

            print("\nNexaShop Agent:")
            print(answer)

        except Exception as error:

            print("\n[ERROR] Agent execution failed:")

            print(
                type(error).__name__,
                str(error)
            )


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    asyncio.run(main())
