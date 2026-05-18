from fastapi import APIRouter

from app.api.v1.encounters import router as encounters_router
from app.api.v1.lab_orders import router as lab_orders_router
from app.api.v1.patients import router as patients_router

api_router = APIRouter()
api_router.include_router(patients_router)
api_router.include_router(encounters_router)
api_router.include_router(lab_orders_router)
