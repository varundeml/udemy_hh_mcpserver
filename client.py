from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client

import asyncio
import traceback


server_params = StdioServerParameters(
    command="npx",
    args=["-y", "@openbnb/mcp-server-airbnb", "--ignore-robots-txt"],
)

# Defines an asynchronous function run (so you’d call it with await run() 
# or asyncio.run(run())). Inside it, you wrap everything in a try to catch errors.
async def run():
    try:
        # stdio_client(server_params) creates a connection to a server process over standard input/output pipes (a common pattern for language servers or tool agents).
        # It yields two async streams:
        # read → how you read messages from the server
        # write → how you send messages to the server
        # So this is the transport layer.
        async with stdio_client(server_params) as (read, write):
        # ClientSession wraps read/write with higher-level protocol logic (message framing, request/response handling).
        # Here,you’re opening a session context (session) on top of the raw pipes.
            async with ClientSession(read, write) as session:
                await session.initialize()

                tools = await session.list_tools()

                print("available tools: ", tools)

                result = await session.call_tool("airbnb_search", arguments={"location": "California"})

                print("Tool result: ", result)
    except Exception as ex:
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(run())
