from fastapi import FastAPI
from contextlib import asynccontextmanager
from managerapi.routers.task import router as task_router
from managerapi.database import database

@asynccontextmanager
async def lifespan(app: FastAPI):
    await database.connect()
    yield
    await database.disconnect()

app = FastAPI(lifespan=lifespan)

app.include_router(task_router)         