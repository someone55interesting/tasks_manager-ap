# ФАЙЛ: app/presentation/api/echo.py
import asyncio
from fastapi import APIRouter, Query
from app.presentation.dependencies import CurrentUser, TaskRepoDep
from app.schemas import TaskResponse

router = APIRouter(prefix="/echo", tags=["Echo"])

@router.get("/sleep-and-echo")
async def sleep_tree_seconds(text: str="hello"):
    await asyncio.sleep(10)
    return {"echo": text, "waited": 10}

@router.get("/tasks", response_model=list[TaskResponse])
async def get_tasks(
    current_user: CurrentUser, repo: TaskRepoDep,
    skip: int = Query(0, ge=0), limit: int = Query(0, ge=1, le=20), is_done: bool | None=None, q: str | None=None
):
    return await repo.get_by_owner(current_user.id, skip, limit, is_done, q)
