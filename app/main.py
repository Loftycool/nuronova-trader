from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.routers.health import router as health_router
from app.routers.prices import router as prices_router
from app.routers.suggestions import router as suggestions_router

app = FastAPI(title=settings.PROJECT_NAME)

# --- CORS: allow everything (dev) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # important
    allow_credentials=False,  # keep false for "*"
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="", tags=["health"])
app.include_router(prices_router, prefix="/prices", tags=["prices"])
app.include_router(suggestions_router, prefix="/suggestions", tags=["suggestions"])

@app.get("/")
def root():
    return {"name": settings.PROJECT_NAME, "status": "ok"}
