from fastapi import FastAPI

from app.core.config import settings
from app.routers import health

app = FastAPI(
    title=settings.APP_NAME,
    description="AI-Powered API Gateway and Observability Platform",
    version="0.1.0",
    debug=settings.DEBUG,
)


app.include_router(health.router)


@app.get("/")
async def root():

    return {
        "message": "AI API Gateway is running",
        "environment": settings.APP_ENV,
        "version": "0.1.0",
    }
