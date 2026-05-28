from sqlalchemy.orm import Session

from database.models import Task

def save_tasks(db: Session, tasks: list):

    for item in tasks:

        task = Task(
            task=item["task"],
            owner=item["owner"],
            deadline=item["deadline"],
            priority=item["priority"]
        )

        db.add(task)

    db.commit()