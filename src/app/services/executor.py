from typing import Any

from fastapi import HTTPException, status

from src.app.schemas.voice import TaskCreate, TaskReplace, TaskUpdate
from src.app.services import tasks as task_store


def execute_instruction(endpoint: str, method: str, params: dict[str, Any]) -> Any:
    normalized_method = method.upper()
    if endpoint == "/tasks" and normalized_method == "GET":
        return task_store.list_tasks()
    if endpoint == "/tasks" and normalized_method == "POST":
        return task_store.create_task(TaskCreate.model_validate(params))

    task_id = params.get("task_id")
    if not isinstance(task_id, int) or isinstance(task_id, bool):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="task_id is required")
    if endpoint != f"/tasks/{task_id}":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported task endpoint")

    try:
        if normalized_method == "PUT":
            return task_store.replace_task(task_id, TaskReplace.model_validate(params))
        if normalized_method == "PATCH":
            return task_store.update_task(task_id, TaskUpdate.model_validate(params))
        if normalized_method == "DELETE":
            task_store.delete_task(task_id)
            return {"message": f"Task {task_id} deleted"}
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found") from exc

    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported task instruction")