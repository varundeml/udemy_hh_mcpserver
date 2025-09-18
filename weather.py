from mcp.server.fastmcp import FastMCP

mcp = FastMCP("weather")

@mcp.tool()
def get_weather(location: str):
    """
    Single-location weather lookup.
    IMPORTANT: This tool accepts exactly one location string (city/state/country) per call.
    If you want weather for multiple places, call this tool separately for each place.
    """
    # replace with real lookup later
    return "The weather is hot and dry"


if __name__ == "__main__":
    mcp.run()