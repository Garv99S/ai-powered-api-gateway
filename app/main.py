from contextlib import asynccontextmanager

from fastapi import FastAPI
from prometheus_client import make_asgi_app

from app.core.config import settings
from app.middleware.metrics import metrics_middleware
from app.monitoring.tracing import configure_tracing
from app.routers import auth, gateway, health
from app.services.redis_client import create_redis_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis = create_redis_client()
    app.state.redis = redis

    try:
        yield
    finally:
        await redis.aclose()


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-Powered API Gateway and Observability Platform",
    version="0.2.0",
    debug=settings.DEBUG,
    lifespan=lifespan,
)

configure_tracing(app)

app.mount("/metrics", make_asgi_app())

app.middleware("http")(metrics_middleware)


app.include_router(health.router)
app.include_router(auth.router)
app.include_router(gateway.router)


@app.get("/")
async def root():

    return {
        "message": "AI API Gateway is running",
        "environment": settings.APP_ENV,
        "version": "0.2.0",
    }
