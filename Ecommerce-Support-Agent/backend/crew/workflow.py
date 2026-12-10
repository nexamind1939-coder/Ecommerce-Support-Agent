
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from crewai_tools import MCPServerAdapter
from mcp import StdioServerParameters


# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("DEEPSEEK_API_KEY", "").strip()
MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat").strip()
BASE_URL = os.getenv(
    "DEEPSEEK_BASE_URL",
    "https://api.deepseek.com"
).strip()

MCP_SERVER = PROJECT_ROOT / "ecommerce_mcp" / "server.py"


def get_deepseek_llm():

    if not API_KEY:
        raise RuntimeError(
            "DEEPSEEK_API_KEY is missing from .env"
        )

    return LLM(
        model=MODEL,
        custom_openai=True,
        base_url=BASE_URL,
        api_key=API_KEY,
        temperature=0.2
    )


# --------------------------------------------------
# CREWAI AGENTS
# --------------------------------------------------

def create_agents(llm, tool_map):

    order_agent = Agent(
        role="Ecommerce Order Management Specialist",
        goal=(
            "Investigate customer order queries using "
            "verified ecommerce order information."
        ),
        backstory=(
            "You specialize in order processing, shipment tracking, "
            "delivery exceptions and order investigations. "
            "You never invent order details."
        ),
        tools=[tool_map["lookup_order"]],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=5
    )

    support_agent = Agent(
        role="Ecommerce Customer Support Specialist",
        goal=(
            "Resolve customer issues accurately using ecommerce "
            "tools, documented policies and support escalation."
        ),
        backstory=(
            "You are an experienced ecommerce support specialist. "
            "You communicate empathetically and use verified "
            "information. You manage carts, explain policies and "
            "escalate unresolved issues through Gmail."
        ),
        tools=[
            tool_map["add_to_cart"],
            tool_map["search_faq"],
            tool_map["escalate_to_support"]
        ],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=7
    )

    managing_agent = Agent(
        role="Ecommerce Operations Manager",
        goal=(
            "Review the investigation and produce one accurate, "
            "professional customer-facing response."
        ),
        backstory=(
            "You oversee ecommerce support quality. You verify "
            "agent findings, enforce store policies and ensure "
            "that unsuccessful email escalations are never "
            "reported as successful."
        ),
        tools=[],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=3
    )

    return managing_agent, order_agent, support_agent


# --------------------------------------------------
# CREWAI WORKFLOW
# --------------------------------------------------

def run_customer_support(customer_query: str):

    customer_query = customer_query.strip()

    if not customer_query:
        raise ValueError("Customer query cannot be empty.")

    if not MCP_SERVER.exists():
        raise FileNotFoundError(
            f"MCP server not found: {MCP_SERVER}"
        )

    llm = get_deepseek_llm()

    # Launch the existing FastMCP server.
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(MCP_SERVER)],
        cwd=str(PROJECT_ROOT),
        env={
            **os.environ,
            "PYTHONPATH": str(PROJECT_ROOT)
        }
    )

    print("\n[NEXASHOP] Starting CrewAI workflow...")
    print("[NEXASHOP] Connecting to FastMCP...")

    # Keep the MCP connection alive throughout crew execution.
    with MCPServerAdapter(server_params) as mcp_tools:

        tool_map = {
            tool.name: tool
            for tool in mcp_tools
        }

        required_tools = {
            "lookup_order",
            "add_to_cart",
            "search_faq",
            "escalate_to_support"
        }

        missing_tools = required_tools - set(tool_map)

        if missing_tools:
            raise RuntimeError(
                "Missing MCP tools: "
                + ", ".join(sorted(missing_tools))
            )

        print(
            f"[NEXASHOP] Discovered {len(tool_map)} MCP tools."
        )

        managing_agent, order_agent, support_agent = (
            create_agents(llm, tool_map)
        )

        # TASK 1: ORDER INVESTIGATION
        order_task = Task(
            description=(
                "Analyze this customer query:\n"
                "{customer_query}\n\n"

                "Determine whether an order investigation is needed.\n\n"

                "Rules:\n"
                "1. Use lookup_order only for order-specific requests.\n"
                "2. If an order ID is missing, ask for it in the result.\n"
                "3. Do not perform unnecessary lookups for general FAQs.\n"
                "4. Never invent order information.\n"
                "5. Return verified findings clearly."
            ),
            expected_output=(
                "Verified order investigation findings or "
                "confirmation that no order lookup was needed."
            ),
            agent=order_agent
        )

        # TASK 2: CUSTOMER SUPPORT
        support_task = Task(
            description=(
                "Resolve the customer's issue:\n"
                "{customer_query}\n\n"

                "Review the order investigation results.\n\n"

                "Rules:\n"
                "1. Use search_faq for store policies and knowledge.\n"
                "2. Use add_to_cart for explicit cart requests.\n"
                "3. Never invent product details, prices or policies.\n"
                "4. Ask for missing essential information.\n"
                "5. Escalate genuinely unresolved issues when appropriate.\n"
                "6. If the customer explicitly requests human support, "
                "use the escalation tool when sufficient details exist.\n"
                "7. Call escalate_to_support at most once per issue.\n"
                "8. Report the actual tool result. Never claim an "
                "email was sent unless the tool returns "
                "ESCALATION_SUCCESS.\n"
                "9. Do not retry failed email delivery automatically.\n"
                "10. Preserve all relevant order and customer details."
            ),
            expected_output=(
                "A complete customer support investigation, including "
                "the actual tool result for any escalation."
            ),
            agent=support_agent,
            context=[order_task]
        )

        # TASK 3: OPERATIONS MANAGER REVIEW
        manager_task = Task(
            description=(
                "Review the original customer request:\n"
                "{customer_query}\n\n"

                "Review the order investigation and support results.\n\n"

                "Produce one professional customer-facing response.\n\n"

                "Quality requirements:\n"
                "1. Answer the customer's actual question.\n"
                "2. Use only verified information.\n"
                "3. Do not invent delivery dates, refunds or decisions.\n"
                "4. Confirm escalation only when the actual tool result "
                "contains ESCALATION_SUCCESS.\n"
                "5. Clearly report ESCALATION_FAILED when applicable.\n"
                "6. Avoid exposing internal credentials or tokens.\n"
                "7. Keep the response concise and empathetic."
            ),
            expected_output=(
                "One accurate, concise customer-ready support response."
            ),
            agent=managing_agent,
            context=[order_task, support_task]
        )

        # SEQUENTIAL CREW
        ecommerce_crew = Crew(
            agents=[
                order_agent,
                support_agent,
                managing_agent
            ],
            tasks=[
                order_task,
                support_task,
                manager_task
            ],
            process=Process.sequential,
            verbose=True
        )

        print("[NEXASHOP] Starting three-agent investigation...")

        result = ecommerce_crew.kickoff(
            inputs={
                "customer_query": customer_query
            }
        )

        print("[NEXASHOP] CrewAI workflow completed.")

        return str(result)
