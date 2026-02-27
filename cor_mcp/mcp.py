from fastmcp import FastMCP
from loguru import logger

from cor_mcp.services.cor_client import CorClient
from cor_mcp.settings import Settings
from cor_mcp.tools.project_tools import ProjectTools
from cor_mcp.tools.time_tools import TimeTools
from cor_mcp.tools.user_tools import UserTools

mcp: FastMCP = FastMCP(
    "COR MCP",
    instructions=(
        "COR MCP is a project time tracking server. Use it to manage projects, "
        "tasks, and time entries in COR — a project management platform. "
        "You can track hours worked by team members, create and query projects/tasks, "
        "manage clients and teams, and log time entries with start/stop timestamps. "
        "Ideal for answering questions like 'how many hours did X spend on project Y' "
        "or 'log 2 hours for today on task Z'."
    ),
)

settings = Settings()
cor_client = CorClient(settings)

logger.info("Initializing COR MCP server")

ProjectTools(mcp, cor_client)
UserTools(mcp, cor_client)
TimeTools(mcp, cor_client)

logger.info("All tools registered")
