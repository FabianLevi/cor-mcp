from __future__ import annotations

import json

from fastmcp import FastMCP
from loguru import logger

from cor_mcp.services.cor_client import CorClient


class TimeTools:
    def __init__(self, mcp: FastMCP, client: CorClient) -> None:
        self.mcp = mcp
        self.client = client
        self._register_tools()

    def _register_tools(self) -> None:
        self.mcp.tool()(self.list_hours)
        self.mcp.tool()(self.create_hours)
        self.mcp.tool()(self.list_clients)
        self.mcp.tool()(self.get_client)

    async def list_hours(
        self,
        page: int = 1,
        filters: str | None = None,
    ) -> str:
        """List tracked time entries with pagination. Each entry represents hours logged by a team member on a task, with start/stop timestamps, duration, and cost. Use this to query how much time was spent on projects, by specific users, or within date ranges. Pass filters as JSON string with keys: dateStart, dateDeadline, clients (list), projects (list), users (list), labels (list), teams (list). Example: '{"users": [123], "dateStart": "2024-01-01"}'."""
        params: dict = {}
        if filters:
            params["filters"] = filters
        result = await self.client.get_paginated("/hours", params=params, page=page)
        return json.dumps(result, default=str)

    async def create_hours(
        self,
        user_id: int,
        task_log_id: int,
        start: str,
        stop: str,
        comments: str | None = None,
    ) -> str:
        """Log a time entry for a user on a task. This is the core time tracking action — records hours worked. start/stop should be ISO datetime strings (e.g. '2024-01-15T09:00:00'). task_log_id is the task to log hours against."""
        data: dict = {
            "user_id": user_id,
            "task_log_id": task_log_id,
            "start": start,
            "stop": stop,
        }
        if comments:
            data["comments"] = comments
        result = await self.client.post("/hours", data=data)
        return json.dumps(result, default=str)

    async def list_clients(self, page: int = 1) -> str:
        """List all clients with pagination. Clients are organizations that own projects. Needed to create projects or filter time entries by client."""
        result = await self.client.get_paginated("/clients", page=page)
        return json.dumps(result, default=str)

    async def get_client(self, client_id: int) -> str:
        """Get a client by their ID. Returns client details including name and associated projects."""
        result = await self.client.get(f"/clients/{client_id}")
        return json.dumps(result, default=str)
