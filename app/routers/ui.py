import logging

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

logger = logging.getLogger(__name__)
templates = Jinja2Templates(directory="app/templates")
router = APIRouter()


@router.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    from app.routers.industries import INDUSTRIES
    from app.services import firestore_client as fs
    try:
        demos = fs.list_demos()
    except Exception as exc:  # noqa: BLE001
        logger.warning("Firestore list failed on UI index: %s", exc)
        demos = []
    return templates.TemplateResponse(
        request,
        "index.html",
        {"industries": INDUSTRIES, "demos": demos},
    )


@router.get("/demos/{demo_id}", response_class=HTMLResponse)
async def demo_detail(request: Request, demo_id: str) -> HTMLResponse:
    from app.services import firestore_client as fs
    try:
        demo = fs.get_demo(demo_id)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Firestore get failed on UI detail: %s", exc)
        demo = None
    if demo is None:
        return HTMLResponse("Demo not found", status_code=404)
    return templates.TemplateResponse(
        request,
        "demo_detail.html",
        {"demo": demo},
    )
