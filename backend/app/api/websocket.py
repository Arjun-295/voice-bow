import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.api.tasks_db import tasks_db, agent_states_db
from app.agent.planner import AgentPlanner
from app.agent.graph import AgentRuntime
from app.llm.provider import get_llm_provider
from app.models.task import PageState, TaskStatus

logger = logging.getLogger(__name__)
router = APIRouter(tags=["websocket"])


@router.websocket("/ws/agent/{task_id}")
async def agent_websocket(websocket: WebSocket, task_id: str):
    await websocket.accept()
    logger.info(f"WebSocket connected for task: {task_id}")

    if task_id not in agent_states_db:
        await websocket.send_json({
            "type": "task_failed",
            "error": f"Task {task_id} not registered. Call POST /api/tasks first."
        })
        await websocket.close()
        return

    state = agent_states_db[task_id]
    task = tasks_db[task_id]
    task.status = TaskStatus.RUNNING

    llm_provider = get_llm_provider()
    planner = AgentPlanner(llm_provider)
    runtime = AgentRuntime(planner)

    # Inform extension that agent is initialized
    await websocket.send_json({
        "type": "task_started",
        "task_id": task_id,
        "instruction": state.user_instruction
    })

    try:
        while not state.is_completed:
            # Wait for message from extension (e.g. initial DOM observation or action result)
            data = await websocket.receive_text()
            message = json.loads(data)
            msg_type = message.get("type")

            if msg_type == "cancel":
                state.status = TaskStatus.CANCELLED
                state.is_completed = True
                task.status = TaskStatus.CANCELLED
                await websocket.send_json({"type": "task_cancelled"})
                break

            incoming_page_state = None
            if "page_state" in message:
                try:
                    incoming_page_state = PageState(**message["page_state"])
                except Exception as e:
                    logger.warning(f"Failed to parse page state: {e}")

            # Notify UI that agent is reasoning
            await websocket.send_json({
                "type": "agent_status",
                "status": "thinking",
                "step": state.current_step
            })

            # Run one ReAct step
            event_payload = await runtime.step(state, incoming_page_state)
            task.current_step = state.current_step
            task.status = state.status

            # Send action or completion/failure to extension
            await websocket.send_json(event_payload)

            if event_payload.get("type") in ["task_completed", "task_failed"]:
                break

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for task: {task_id}")
    except Exception as e:
        logger.exception(f"Error in websocket loop for task {task_id}: {e}")
        try:
            await websocket.send_json({
                "type": "task_failed",
                "error": str(e)
            })
        except Exception:
            pass
    finally:
        logger.info(f"Closed session for task {task_id}")
