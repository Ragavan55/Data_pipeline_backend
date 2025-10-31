# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core import database
from .core.config import settings
from .routes import (
    ingest, analyze, report, profile, validate, clean, enrich, deduplicate, monitor, ml, chat
)

app = FastAPI(title="Global AI Data Quality Intelligence Platform - Backend")

# Create db tables
database.Base.metadata.create_all(bind=database.engine)

# Enable CORS for local frontend during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(ingest.router)
app.include_router(analyze.router)
app.include_router(report.router)
app.include_router(profile.router)
app.include_router(validate.router)
app.include_router(clean.router)
app.include_router(enrich.router)
app.include_router(deduplicate.router)
app.include_router(monitor.router)
app.include_router(ml.router)
app.include_router(chat.router)

@app.get("/")
def root():
    return {"message": "Global AI Data Quality Intelligence Platform Backend running"}