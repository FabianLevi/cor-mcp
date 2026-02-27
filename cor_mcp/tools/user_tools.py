from __future__ import annotations

import json

from fastmcp import FastMCP
from loguru import logger

from cor_mcp.services.cor_client import CorClient


class UserTools:
    def __init__(self, mcp: FastMCP, client: CorClient) -> None:
        self.mcp = mcp
        self.client = client
        self._register_tools()

    def _register_tools(self) -> None:
        self.mcp.tool()(self.list_users)
        self.mcp.tool()(self.get_user)
        self.mcp.tool()(self.list_teams)
        self.mcp.tool()(self.get_team)
        self.mcp.tool()(self.list_brands)

    async def list_users(self, page: int = 1, filters: str | None = None) -> str:
        """List all team members with pagination. Users are the people who log time on tasks. Optionally pass filters as JSON string."""
        params: dict = {}
        if filters:
            params["filters"] = filters
        result = await self.client.get_paginated("/users", params=params, page=page)
        return json.dumps(result, default=str)

    async def get_user(self, user_id: int) -> str:
        """Get a user by their ID. Returns details including name, email, role, and labels. Use to identify who to log time for."""
        result = await self.client.get(f"/users/{user_id}")
        return json.dumps(result, default=str)

    async def list_teams(self, page: int = 1) -> str:
        """List all teams with pagination. Teams group users for filtering time entries and project assignments."""
        result = await self.client.get_paginated("/teams", page=page)
        return json.dumps(result, default=str)

    async def get_team(self, team_id: int) -> str:
        """Get a team by its ID. Returns team details and member list for time tracking and project assignment."""
        result = await self.client.get(f"/teams/{team_id}")
        return json.dumps(result, default=str)

    async def list_brands(self, page: int = 1) -> str:
        """List all brands with pagination. Brands can be assigned to projects for organizational grouping."""
        result = await self.client.get_paginated("/brands", page=page)
        return json.dumps(result, default=str)
