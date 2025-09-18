from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.utilities.types import Image

import pyautogui
import io

mcp = FastMCP("capture_screenshot demo")

@mcp.tool()
def capture_screenshot() -> Image:
    """
    Capture the current screen and return the image. 
    Use this tool when user requests to click a screenshot of their activity
    """
    buffer = io.BytesIO()

    screenshot = pyautogui.screenshot()
    screenshot.convert("RGB").save(buffer, format="JPEG", quality= 60, optimize=True)
    return Image(data=buffer.getvalue(), format="jpeg")

if __name__ == "__main__":
    mcp.run()