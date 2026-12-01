from fastapi import FastAPI

from app.routers import health, industries

app = FastAPI(title="my-scion-fabric-serving")
app.include_router(health.router)
app.include_router(industries.router, prefix="/api/v1")
