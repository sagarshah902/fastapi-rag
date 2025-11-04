from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import ingest, chat
from .db.db import init_db
from .core.logger import logger
from .core.config import settings

app = FastAPI(title=settings.APP_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingest.router)
app.include_router(chat.router)

@app.on_event("startup")
def on_startup():
    logger.info("Initializing DB...")
    init_db()
    logger.info("App started.")
