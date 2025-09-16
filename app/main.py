from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db import Base, engine
from app.core.config import settings
from app.routers import auth, decisions, fo, trades, health

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.PROJECT_NAME)

# DEV CORS (simple + Bearer token)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # dev only
    allow_credentials=False,   # no cookies; using Authorization header
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(decisions.router)
app.include_router(fo.router)
app.include_router(trades.router)

@app.get("/")
def root():
    return {"name": settings.PROJECT_NAME}
