from src.app.schemas.voice import Task, TaskCreate, TaskReplace, TaskUpdate


tasks: list[Task] = []
_next_id = 1


def list_tasks() -> list[Task]:
    return tasks.copy()


def create_task(payload: TaskCreate) -> Task:
    global _next_id
    task = Task(id=_next_id, title=payload.title, done=payload.done)
    _next_id += 1
    tasks.append(task)
    return task


def get_task(task_id: int) -> Task:
    for task in tasks:
        if task.id == task_id:
            return task
    raise KeyError(task_id)


def replace_task(task_id: int, payload: TaskReplace) -> Task:
    task = get_task(task_id)
    task.title = payload.title
    task.done = payload.done
    return task


def update_task(task_id: int, payload: TaskUpdate) -> Task:
    task = get_task(task_id)
    if payload.title is not None:
        task.title = payload.title
    if payload.done is not None:
        task.done = payload.done
    return task


def delete_task(task_id: int) -> Task:
    task = get_task(task_id)
    tasks.remove(task)
    return task