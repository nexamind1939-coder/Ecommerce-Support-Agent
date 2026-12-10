@mcp.tool()
def escalate_to_support(message: str) -> str:
    """Send a customer issue to human support by email."""

    with redirect_stdout(sys.stderr):
        result = escalate(message)

    print(
        f"[MCP EMAIL RESULT] {result}",
        file=sys.stderr,
        flush=True
    )

    return result
