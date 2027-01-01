from fastapi import APIRouter, HTTPException
from typing import List
from datetime import datetime, timezone
from app.models.task import Task, TaskCreate, TaskStatus
from app.agent.state import AgentState
from app.api.tasks_db import tasks_db, agent_states_db

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.post("", response_model=Task)
async def create_task(payload: TaskCreate):
    task = Task(instruction=payload.instruction)
    tasks_db[task.task_id] = task

    agent_state = AgentState(
        task_id=task.task_id,
        user_instruction=payload.instruction,
        current_url=payload.initial_url,
    )
    agent_states_db[task.task_id] = agent_state
    return task


@router.get("", response_model=List[Task])
async def list_tasks():
    return list(tasks_db.values())


@router.get("/{task_id}", response_model=Task)
async def get_task(task_id: str):
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks_db[task_id]


@router.post("/{task_id}/cancel", response_model=Task)
async def cancel_task(task_id: str):
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    task = tasks_db[task_id]
    task.status = TaskStatus.CANCELLED
    task.updated_at = datetime.now(timezone.utc)

    if task_id in agent_states_db:
        agent_states_db[task_id].status = TaskStatus.CANCELLED
        agent_states_db[task_id].is_completed = True

    return task
