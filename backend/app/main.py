from __future__ import annotations

import logging
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine, get_session
from .routers import dashboard, projects, runs, workflows
from .services import seed_demo_data

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

if not os.getenv("ORCHESTRATOR_SKIP_SEED"):
    with get_session() as session:
        seed_demo_data(session)
        logger.info("Demo data seeded successfully")

app = FastAPI(title="Claude Automation Orchestrator", version="1.0.0")

# CORS Configuration - restrict origins for security
allowed_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
logger.info(f"CORS allowed origins: {allowed_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(projects.router)
app.include_router(workflows.router)
app.include_router(runs.router)
app.include_router(dashboard.router)


@app.get("/healthz")
def health_check():
    return {"status": "ok"}
