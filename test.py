# # basic tool

# import random
# from fastmcp import FastMCP

# # create a fastmcp demo local server instance
# mcp = FastMCP(name="demo")


# @mcp.tool()
# def roll_dice(n_dice: int = 1):
#     """roll a n_dice 6-sided dice and return the result"""
#     return [random.randint(1,6) for _ in range(n_dice)]

# @mcp.tool()
# def add_two_numbers(a:float, b:float):
#     """add two numbers togather"""
#     return a + b


# if __name__ == "__main__":
#     mcp.run(transport='http', host='0.0.0.0', port=8000)


from fastmcp import FastMCP
import aiosqlite
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

if __name__ == "__main__":
    print(DATA_DIR)