from fastmcp import FastMCP


mcp = FastMCP.as_proxy(
    "https://job-hunter.fastmcp.app/mcp",
    name = "job hunter"
)


if __name__ == "__main__":
    mcp.run()