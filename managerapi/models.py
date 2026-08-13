from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

#task schema
class TaskIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    completed: bool = False
    due_date: Optional[datetime] = None

class TaskUpdate(BaseModel):
    title : Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    completed: Optional[bool] = None
    due_date: Optional[datetime] = None

class TaskResponse(TaskIn):
    id: int
    created_at : datetime
    updated_at : Optional[datetime] = None

    

