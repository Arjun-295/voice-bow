# VoicePilot API & WebSocket Protocol

## REST Endpoints

### `POST /api/tasks`
Create a new agent task.
```json
// Request
{
  "instruction": "Search Google for React",
  "initial_url": "https://google.com"
}

// Response
{
  "task_id": "uuid",
  "status": "created",
  "instruction": "Search Google for React"
}
```

### `GET /api/tasks/{task_id}`
Retrieve task status and action history.

### `POST /api/tasks/{task_id}/cancel`
Cancel an active task.

---

## WebSocket Protocol (`/ws/agent/{task_id}`)

### Messages from Backend to Extension:
- `agent_action`: e.g. `{ "type": "agent_action", "action": "click", "element_id": "e1" }`
- `agent_status`: e.g. `{ "type": "agent_status", "status": "thinking", "step": 1 }`
- `confirmation_required`: e.g. `{ "type": "confirmation_required", "action": "send_email", "details": "..." }`
- `task_completed`: `{ "type": "task_completed", "summary": "Found React docs" }`
- `task_failed`: `{ "type": "task_failed", "error": "Element not found" }`

### Messages from Extension to Backend:
- `action_result`: `{ "type": "action_result", "success": true, "page_state": { ... } }`
- `page_updated`: `{ "type": "page_updated", "page_state": { ... } }`
- `confirmation_response`: `{ "type": "confirmation_response", "confirmed": true }`
