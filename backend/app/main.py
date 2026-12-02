from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app import models
from app.database import Base, engine
from app.database import SessionLocal
from app.services.seed import seed_database
from app.api.auth import router as auth_router
from app.api.dashboard import router as dashboard_router
from app.api.n8n_test import router as n8n_test_router
from app.api.content_ideas import router as content_ideas_router
from app.api.content_library import router as content_library_router

Base.metadata.create_all(bind=engine)

from app.database import engine

app = FastAPI(
    title="Nexa Content Studio API",
    description="Backend API for managing AI-generated content",
    version="1.0.0",
)

app.include_router(auth_router, prefix="/api")
app.include_router(n8n_test_router, prefix="/api")
app.include_router(dashboard_router, prefix="/api")
app.include_router(content_ideas_router, prefix="/api")
app.include_router(content_library_router, prefix="/api")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "Nexa Content Studio API is running"}


@app.on_event("startup")
def startup_event():
    db = SessionLocal()

    try:
        seed_database(db)
        print("Database roles and permissions initialized.")
    finally:
        db.close()

@app.get("/api/health")
def health_check():
    return {"status": "healthy"}

@app.get("/api/health/db")
def database_health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except SQLAlchemyError:
        return {
            "status": "unhealthy",
            "database": "disconnected"
        }
