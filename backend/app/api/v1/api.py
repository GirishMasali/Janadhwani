from fastapi import APIRouter
from backend.app.api.v1.endpoints import auth, complaints, dashboard, locations, speech

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(complaints.router, prefix="/complaints", tags=["Complaints"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
api_router.include_router(locations.router, prefix="/locations", tags=["Locations"])
api_router.include_router(speech.router, prefix="/speech", tags=["Speech"])
