from mcp.server.fastmcp import FastMCP

mcp = FastMCP("local_notes")

@mcp.tool()
def add_notes_to_file(content: str):
    """
    Appends the given content to a local .txt file
    Args:
        content: The text content to append
    """
    file_name = "notes.txt"

    try:
        with open(file_name, "a", encoding="utf-8") as f:
            f.write(f"{content}\n")

        return f"Content appended to {file_name}"
    except Exception as ex:
        return f"Error appending to file {file_name}: {ex}"
    
@mcp.tool()
def read_notes():
    """
    Appends the given content to a local notes file
    Args:
        content: The text content to append
    """
    file_name = "notes.txt"

    try:
        with open(file_name, "r", encoding="utf-8") as f:
            notes = f.read()

        return notes if notes else 'No notes found'
    except Exception as ex:
        return f"Error reading from file {file_name}: {ex}"
    

if __name__ == "__main__":
    mcp.run()