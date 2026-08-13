from fastapi import APIRouter, Query, HTTPException, status
from managerapi.database import task_table, database
from managerapi.models import TaskIn, TaskResponse, TaskUpdate
from typing import Optional
from datetime import datetime

router = APIRouter()

async def find_task(task_id: int):
    query = task_table.select().where(task_table.c.id == task_id)
    return await database.fetch_one(query)

@router.post('/task',response_model=TaskResponse, status_code=status.HTTP_201_CREATED,)
async def create_task(task: TaskIn):
    data = task.model_dump()
    query = task_table.insert().values(data)
    last_record_id = await database.execute(query)
    created_task = await find_task(last_record_id)
    return created_task

@router.get('/tasks', response_model=list[TaskResponse])
async def get_all_tasks(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    completed: Optional[bool] = None,
):
    query = task_table.select()
    if completed is not None:
        query = query.where(task_table.c.completed == completed)
    
    query = query.offset(skip).limit(limit)
    return await database.fetch_all(query)

@router.get('/tasks/{task_id}', response_model=TaskResponse)
async def get_task_by_id(task_id:int):
    task = await find_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail='Task not found')
    return task

@router.patch('/tasks/{task_id}', response_model=TaskResponse)
async def update_task(task_id: int, task_update:TaskUpdate):
    existing_task = await find_task(task_id)
    if not existing_task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = task_update.model_dump(exclude_unset=True)
    if update_data:
        update_data['updated_at'] = datetime.utcnow()
        query = task_table.update().where(task_table.c.id==task_id).values(**update_data)
        await database.execute(query)

    updated_task = await find_task(task_id)
    return updated_task

@router.delete('/tasks/{task_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id:int):
    task = await find_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail='Task not found')
    query = task_table.delete().where(task_table.c.id == task_id)
    await database.execute(query)
    return None

