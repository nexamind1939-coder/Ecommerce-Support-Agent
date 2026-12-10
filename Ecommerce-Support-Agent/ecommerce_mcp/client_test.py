
import asyncio
from fastmcp import Client


async def main():
    async with Client("mcp/server.py") as client:

        result = await client.call_tool(
            "lookup_order",
            {"message": "Where is my order ORD-1001?"}
        )

        print("\nMCP TOOL RESULT:")
        print(result)


if __name__ == "__main__":
    asyncio.run(main())
