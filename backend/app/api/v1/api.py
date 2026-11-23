from fastapi import APIRouter
from backend.app.api.v1.endpoints import complaints, dashboard, locations

api_router = APIRouter()
api_router.include_router(complaints.router, prefix="/complaints", tags=["Complaints"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
api_router.include_router(locations.router, prefix="/locations", tags=["Locations"])
