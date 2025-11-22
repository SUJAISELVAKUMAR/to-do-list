from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas
from database import engine, SessionLocal

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastAPI To-Do List")

# DB dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def home():
    return {"message": "FastAPI To-Do List Running!"}

# Create task
@app.post("/todos/", response_model=schemas.Todo)
def create_task(todo: schemas.TodoCreate, db: Session = Depends(get_db)):
    new_task = models.Todo(title=todo.title, description=todo.description)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

# Get all tasks
@app.get("/todos/", response_model=list[schemas.Todo])
def get_tasks(db: Session = Depends(get_db)):
    return db.query(models.Todo).all()

# Update task
@app.put("/todos/{task_id}", response_model=schemas.Todo)
def update_task(task_id: int, task: schemas.TodoUpdate, db: Session = Depends(get_db)):
    db_task = db.query(models.Todo).filter(models.Todo.id == task_id).first()

    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    db_task.title = task.title
    db_task.description = task.description
    db_task.completed = task.completed

    db.commit()
    db.refresh(db_task)
    return db_task

# Delete task
@app.delete("/todos/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Todo).filter(models.Todo.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()
    return {"message": "Task deleted successfully"}
