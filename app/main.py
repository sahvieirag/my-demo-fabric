from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routers import (
    demos,
    export,
    guardrail,
    health,
    industries,
    live_catalog,
    live_demos,
    ui,
)

app = FastAPI(title="my-scion-fabric-serving")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(health.router)
app.include_router(industries.router, prefix="/api/v1")
app.include_router(demos.router, prefix="/api/v1")
app.include_router(export.router, prefix="/api/v1")
app.include_router(guardrail.router, prefix="/api/v1")
app.include_router(live_catalog.router, prefix="/api/v1")
app.include_router(live_demos.router, prefix="/api/v1")
app.include_router(ui.router)
