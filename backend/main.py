from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.routers import pharmacies, geometry, districts

app = FastAPI()

app.include_router(pharmacies.router)
app.include_router(geometry.router)
app.include_router(districts.router)

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static",
)


@app.get("/")
def root():
    index_path = FRONTEND_DIR / "index.html"
    return FileResponse(index_path)