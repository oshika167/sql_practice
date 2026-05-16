from fastapi import FastAPI

from app.api.v1 import api_router
from app.config import settings

app = FastAPI(title="Lab System", version="0.1.0", debug=settings.debug)
app.include_router(api_router, prefix="/api/v1")
