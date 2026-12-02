import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.api.routes import (
    assistant_reports,
    auth,
    design,
    location_cost_finance,
    project_manager,
    projects,
    properties_industrial,
    vastu_panchanga,
)
from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine
from app.data.seed_data import seed_initial_data
import app.models  # noqa: F401

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("buildwise")
settings = get_settings()
limiter = Limiter(key_func=get_remote_address, default_limits=["120/minute"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing BuildWise AI database schema and seed data...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()
    yield
    logger.info("Shutting down BuildWise AI backend.")


app = FastAPI(
    title="BuildWise AI — Intelligent Home & Industrial Construction Planner",
    version=settings.APP_VERSION,
    description="Production planning, CAD schematic, cost estimation, Vastu/Panchanga, GIS, financial, and project management API.",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=r"https://.*\.(app\.github\.dev|vercel\.app|onrender\.com)",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url)
    return JSONResponse(status_code=500, content={"detail": "An unexpected server error occurred. Please try again."})


API_PREFIX = "/api/v1"
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(projects.router, prefix=API_PREFIX)
app.include_router(design.router, prefix=API_PREFIX)
app.include_router(vastu_panchanga.router, prefix=API_PREFIX)
app.include_router(location_cost_finance.router, prefix=API_PREFIX)
app.include_router(properties_industrial.router, prefix=API_PREFIX)
app.include_router(project_manager.router, prefix=API_PREFIX)
app.include_router(assistant_reports.router, prefix=API_PREFIX)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": settings.APP_NAME, "version": settings.APP_VERSION}
