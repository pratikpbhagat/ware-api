from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.routes import auth, boxes, categories, items, media, products, users, warehouses
from app.config import get_settings

settings = get_settings()

app = FastAPI(
    title="WareAPI",
    description="Warehouse inventory REST API — products, boxes, items, media, and a transactional audit trail.",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(categories.router)
app.include_router(warehouses.router)
app.include_router(boxes.router)
app.include_router(items.router)
app.include_router(media.router)
app.include_router(users.router)

if settings.storage_backend == "local":
    Path(settings.local_media_root).mkdir(parents=True, exist_ok=True)
    app.mount(settings.local_media_url_prefix, StaticFiles(directory=settings.local_media_root), name="media")


@app.get("/health", tags=["health"])
def health_check() -> dict:
    return {"status": "ok"}
