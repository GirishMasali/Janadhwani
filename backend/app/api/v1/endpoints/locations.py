from typing import List, Optional
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import get_db_session
from backend.app.services.location_service import (
    LocationService,
    LocationHotspotsResponse,
    GeoJSONFeatureCollection,
)
from backend.app.nlp.preprocessing.location_extractor import (
    ExtractedLocation,
    BENGALURU_LOCATIONS_GAZETTEER,
)

router = APIRouter()


class LocationExtractRequest(BaseModel):
    text: str


@router.get(
    "/hotspots",
    response_model=LocationHotspotsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get municipal ward-level grievance hotspots and chronic failure analysis"
)
async def get_ward_hotspots(db: AsyncSession = Depends(get_db_session)):
    """Computes spatial density, severity index, and chronic recurring hotspots."""
    return await LocationService.get_ward_hotspots(db)


@router.get(
    "/geojson",
    response_model=GeoJSONFeatureCollection,
    status_code=status.HTTP_200_OK,
    summary="Get spatial GeoJSON feature collection for interactive GIS mapping"
)
async def get_geojson(db: AsyncSession = Depends(get_db_session)):
    """Returns Point geometries and hotspot properties formatted for GIS/Map rendering."""
    return await LocationService.get_geojson(db)


@router.get(
    "/wards",
    status_code=status.HTTP_200_OK,
    summary="Get reference Bengaluru BBMP municipal wards and centroids"
)
async def get_wards_reference():
    """Returns static master gazetteer of municipal wards and spatial centroids."""
    return {
        "total": len(BENGALURU_LOCATIONS_GAZETTEER),
        "wards": BENGALURU_LOCATIONS_GAZETTEER
    }


@router.post(
    "/extract",
    response_model=Optional[ExtractedLocation],
    status_code=status.HTTP_200_OK,
    summary="Extract municipal ward and locality entities from Kannada grievance text"
)
async def extract_location_from_text(payload: LocationExtractRequest):
    """Directly extracts ward numbers, landmarks, and spatial coordinates from text."""
    return LocationService.extract_location(payload.text)
