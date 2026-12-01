from fastapi import FastAPI

from app.routers import demos, health, industries

app = FastAPI(title="my-scion-fabric-serving")
app.include_router(health.router)
app.include_router(industries.router, prefix="/api/v1")
app.include_router(demos.router, prefix="/api/v1")
