from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine, get_session
from .routers import dashboard, projects, runs, workflows
from .services import seed_demo_data

Base.metadata.create_all(bind=engine)

if not os.getenv("ORCHESTRATOR_SKIP_SEED"):
    with get_session() as session:
        seed_demo_data(session)

app = FastAPI(title="Claude Automation Orchestrator", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects.router)
app.include_router(workflows.router)
app.include_router(runs.router)
app.include_router(dashboard.router)


@app.get("/healthz")
def health_check():
    return {"status": "ok"}
