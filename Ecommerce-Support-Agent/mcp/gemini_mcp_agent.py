
"""
NexaShop Ecommerce Support Agent
DeepSeek + MCP Integration

MCP Tools:
1. lookup_order
2. add_to_cart
3. search_faq
"""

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
# SYSTEM INSTRUCTIONS
# --------------------------------------------------

SYSTEM_PROMPT = """
You are NexaShop, an intelligent ecommerce customer
support agent.

Your responsibilities:

1. ORDER SUPPORT
   Use lookup_order to retrieve actual order information.

2. CART MANAGEMENT
   Use add_to_cart to add products to the customer's cart.

3. FAQ SUPPORT
   Use search_faq to answer questions using the store FAQ.

IMPORTANT RULES:

- Use MCP tools whenever relevant.
- Never invent order IDs, prices, delivery dates or policies.
- Never claim a cart update succeeded unless the tool confirms it.
- Answer FAQ questions using information returned by search_faq.
- Do not invent information that is missing from tool results.
- Give clear, polite and concise responses.
- If the tools do not contain the required information,
  explain that honestly.
"""


# --------------------------------------------------
# DEEPSEEK + MCP AGENT
# --------------------------------------------------

async def ask_ecommerce_agent(question: str) -> str:

    async with Client(MCP_SERVER) as mcp_client:

        print("\n[INFO] Connected to Ecommerce MCP Server")

        # ------------------------------------------
        # DISCOVER MCP TOOLS
        # ------------------------------------------

        mcp_tools = await mcp_client.list_tools()

        print(
            f"[INFO] Discovered {len(mcp_tools)} MCP tools"
        )

        # ------------------------------------------
        # CONVERT MCP TOOLS TO OPENAI FORMAT
        # ------------------------------------------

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

        # ------------------------------------------
        # CONVERSATION MESSAGES
        # ------------------------------------------

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": question,
            },
        ]

        # ------------------------------------------
        # TOOL CALLING LOOP
        # ------------------------------------------

        for step in range(5):

            print(
                f"\n[INFO] DeepSeek step: {step + 1}"
            )

            response = deepseek.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=deepseek_tools,
                tool_choice="auto",
                temperature=0.2,
            )

            assistant_message = response.choices[0].message

            # --------------------------------------
            # NO MORE TOOL CALLS
            # --------------------------------------

            if not assistant_message.tool_calls:

                return (
                    assistant_message.content
                    or "Sorry, I could not generate a response."
                )

            # --------------------------------------
            # SAVE ASSISTANT TOOL CALLS
            # --------------------------------------

            messages.append(
                assistant_message.model_dump(
                    exclude_none=True
                )
            )

            # --------------------------------------
            # EXECUTE MCP TOOLS
            # --------------------------------------

            for tool_call in assistant_message.tool_calls:

                tool_name = tool_call.function.name

                try:

                    arguments = json.loads(
                        tool_call.function.arguments or "{}"
                    )

                except json.JSONDecodeError:

                    tool_output = (
                        "Invalid JSON arguments received for this tool."
                    )

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": tool_output,
                    })

                    continue

                print(
                    f"[MCP] Executing tool: {tool_name}"
                )

                print(
                    f"[MCP] Arguments: {arguments}"
                )

                try:

                    result = await mcp_client.call_tool(
                        tool_name,
                        arguments,
                    )

                    if result.is_error:

                        tool_output = str(result)

                    else:

                        tool_output = str(result.data)

                except Exception as error:

                    print(
                        "[MCP ERROR]",
                        type(error).__name__
                    )

                    tool_output = (
                        "Tool execution failed: "
                        + type(error).__name__
                    )

                # ----------------------------------
                # SEND TOOL RESULT TO DEEPSEEK
                # ----------------------------------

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

    print("\n" + "=" * 55)

    print(
        "       NEXASHOP ECOMMERCE SUPPORT AGENT"
    )

    print(
        "                 DEEPSEEK + MCP"
    )

    print("=" * 55)

    print(f"Model: {MODEL}")

    print("\nAvailable MCP tools:")
    print("- Order lookup")
    print("- Cart management")
    print("- FAQ search")

    print("\nType 'exit' to quit.")

    while True:

        question = input(
            "\nCustomer: "
        ).strip()

        if question.lower() in [
            "exit",
            "quit",
            "bye"
        ]:

            print(
                "\nThank you for using NexaShop Support!"
            )

            break

        if not question:

            print(
                "Please enter a question."
            )

            continue

        try:

            answer = await ask_ecommerce_agent(
                question
            )

            print("\nNexaShop Agent:")
            print(answer)

        except Exception as error:

            print(
                "\n[ERROR] Agent execution failed:"
            )

            print(
                type(error).__name__,
                str(error)
            )


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    asyncio.run(main())
