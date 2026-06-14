from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Task
from backend.schemas import TaskCreate

router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)


@router.post("/{user_id}")
def create_task(
    user_id: int,
    task: TaskCreate,
    db: Session = Depends(get_db)
):

    new_task = Task(
        title=task.title,
        description=task.description,
        user_id=user_id
    )

    db.add(new_task)
    db.commit()

    return {
        "message": "Task Created"
    }


@router.get("/{user_id}")
def get_tasks(
    user_id: int,
    db: Session = Depends(get_db)
):

    return db.query(Task).filter(
        Task.user_id == user_id
    ).all()


@router.put("/complete/{task_id}")
def complete_task(
    task_id: int,
    db: Session = Depends(get_db)
):

    task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if task:
        task.status = "Completed"
        db.commit()

    return {
        "message": "Task Completed"
    }


@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db)
):

    task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if task:
        db.delete(task)
        db.commit()

    return {
        "message": "Deleted"
    }