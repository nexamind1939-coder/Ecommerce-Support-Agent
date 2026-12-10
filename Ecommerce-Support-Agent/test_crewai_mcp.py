
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from mcp import StdioServerParameters
from crewai_tools import MCPServerAdapter

PROJECT_ROOT = Path(__file__).resolve().parent

load_dotenv(PROJECT_ROOT / ".env")

MCP_SERVER = PROJECT_ROOT / "ecommerce_mcp" / "server.py"

if not MCP_SERVER.exists():
    raise FileNotFoundError(f"MCP server not found: {MCP_SERVER}")

server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(MCP_SERVER)],
    cwd=str(PROJECT_ROOT),
    env=os.environ.copy(),
)

print("Connecting CrewAI to NexaShop MCP server...")

with MCPServerAdapter(server_params) as tools:

    print("\nCrewAI MCP connection successful!")
    print(f"Discovered {len(tools)} tools:\n")

    for tool in tools:
        print(f"- {tool.name}")

print("\nMCP connection closed successfully.")
