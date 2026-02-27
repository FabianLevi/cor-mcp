from __future__ import annotations

import json

from fastmcp import FastMCP
from loguru import logger

from cor_mcp.services.cor_client import CorClient


class ProjectTools:
    def __init__(self, mcp: FastMCP, client: CorClient) -> None:
        self.mcp = mcp
        self.client = client
        self._register_tools()

    def _register_tools(self) -> None:
        self.mcp.tool()(self.list_projects)
        self.mcp.tool()(self.get_project)
        self.mcp.tool()(self.create_project)
        self.mcp.tool()(self.list_tasks)
        self.mcp.tool()(self.get_task)
        self.mcp.tool()(self.create_task)

    async def list_projects(self, page: int = 1, filters: str | None = None) -> str:
        """List all tracked projects with pagination. Projects are the top-level containers for tasks and time entries. Optionally pass filters as JSON string (e.g. '{"client_id": 123}')."""
        params: dict = {}
        if filters:
            params["filters"] = filters
        result = await self.client.get_paginated("/projects", params=params, page=page)
        return json.dumps(result, default=str)

    async def get_project(self, project_id: int) -> str:
        """Get a project by its ID. Returns full details including status, client, dates, time estimates, and tracked hours."""
        result = await self.client.get(f"/projects/{project_id}")
        return json.dumps(result, default=str)

    async def create_project(
        self,
        name: str,
        client_id: int,
        brand_id: int | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        description: str | None = None,
    ) -> str:
        """Create a new project for time tracking. Projects belong to a client and contain tasks where hours are logged. Dates should be YYYY-MM-DD format."""
        data: dict = {"name": name, "client_id": client_id}
        if brand_id is not None:
            data["brand_id"] = brand_id
        if start_date:
            data["start_date"] = start_date
        if end_date:
            data["end_date"] = end_date
        if description:
            data["description"] = description
        result = await self.client.post("/projects", data=data)
        return json.dumps(result, default=str)

    async def list_tasks(
        self,
        page: int = 1,
        project_id: int | None = None,
        filters: str | None = None,
    ) -> str:
        """List tasks with pagination. Tasks are units of work within a project where team members log their hours. Optionally filter by project_id or pass filters as JSON string."""
        params: dict = {}
        if project_id is not None:
            params["project_id"] = project_id
        if filters:
            params["filters"] = filters
        result = await self.client.get_paginated("/tasks", params=params, page=page)
        return json.dumps(result, default=str)

    async def get_task(self, task_id: int) -> str:
        """Get a task by its ID. Returns details including status, assigned collaborators, dates, and time estimates."""
        result = await self.client.get(f"/tasks/{task_id}")
        return json.dumps(result, default=str)

    async def create_task(
        self,
        title: str,
        project_id: int,
        deadline: str | None = None,
        description: str | None = None,
        estimated: float | None = None,
        priority: int | None = None,
    ) -> str:
        """Create a new task within a project. Tasks are where team members log time entries. Deadline should be YYYY-MM-DD format. Estimated is in hours. Priority is an integer."""
        data: dict = {"title": title, "project_id": project_id}
        if deadline:
            data["deadline"] = deadline
        if description:
            data["description"] = description
        if estimated is not None:
            data["estimated"] = estimated
        if priority is not None:
            data["priority"] = priority
        result = await self.client.post("/tasks", data=data)
        return json.dumps(result, default=str)
