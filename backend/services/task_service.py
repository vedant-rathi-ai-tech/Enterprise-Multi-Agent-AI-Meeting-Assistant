from sqlalchemy.orm import Session
from database.models import Task

def save_tasks(db: Session, tasks: list):
    
    for task in tasks:

       existing_task = db.query(Task).filter(
         Task.task == task["task"],
         Task.owner == task["owner"],
         Task.deadline == task["deadline"]
       ).first()

       if existing_task:
        continue

       db_task = Task(
        task=task["task"],
        owner=task["owner"],
        deadline=task["deadline"],
        priority=task["priority"]
       )

       db.add(db_task)

    db.commit()
    
