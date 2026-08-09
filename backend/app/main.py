"""FastAPI application: project and file APIs."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.config import Settings, get_settings
from app.workspace import service


class CreateProjectRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    language: str | None = None


class WriteFileRequest(BaseModel):
    content: str


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(title="novelist-app", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://127.0.0.1:5173",
            "http://localhost:5173",
            "http://127.0.0.1:4173",
            "http://localhost:4173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "locale": settings.app_locale}

    @app.get("/api/projects")
    def get_projects() -> dict[str, Any]:
        projects = service.list_projects(settings)
        return {
            "projects": [
                {
                    "id": p.id,
                    "title": p.title,
                    "path": p.path,
                    "updatedAt": p.updated_at,
                }
                for p in projects
            ]
        }

    @app.post("/api/projects", status_code=201)
    def post_project(body: CreateProjectRequest) -> dict[str, Any]:
        try:
            project = service.create_project(settings, body.title, body.language)
        except FileExistsError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except RuntimeError as exc:
            raise HTTPException(status_code=500, detail=str(exc)) from exc
        return {
            "id": project.id,
            "title": project.title,
            "path": project.path,
            "updatedAt": project.updated_at,
            "bootstrap": True,
        }

    @app.get("/api/projects/{project_id}/tree")
    def get_tree(project_id: str) -> dict[str, Any]:
        try:
            tree = service.build_tree(settings, project_id)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"tree": _tree_to_dict(tree)}

    @app.get("/api/projects/{project_id}/files/{file_path:path}")
    def get_file(project_id: str, file_path: str) -> dict[str, str]:
        try:
            content = service.read_file(settings, project_id, file_path)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"path": file_path, "content": content}

    @app.put("/api/projects/{project_id}/files/{file_path:path}")
    def put_file(project_id: str, file_path: str, body: WriteFileRequest) -> dict[str, str]:
        try:
            service.write_file(settings, project_id, file_path, body.content)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"path": file_path, "status": "saved"}

    return app


def _tree_to_dict(node: service.TreeNode) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "name": node.name,
        "path": node.path,
        "type": node.type,
    }
    if node.children is not None:
        payload["children"] = [_tree_to_dict(child) for child in node.children]
    return payload


app = create_app()
