"""
Main API router.
"""
from fastapi import APIRouter
from app.api.v1.endpoints import (
    warm_intro,
    expertise,
    outreach,
    marketplace,
    events,
    connections,
    profiles,
)

api_router = APIRouter()

api_router.include_router(warm_intro.router, prefix="/warm-intro", tags=["warm-intro"])
api_router.include_router(expertise.router, prefix="/expertise", tags=["expertise"])
api_router.include_router(outreach.router, prefix="/outreach", tags=["outreach"])
api_router.include_router(marketplace.router, prefix="/marketplace", tags=["marketplace"])
api_router.include_router(events.router, prefix="/events", tags=["events"])
api_router.include_router(connections.router, prefix="/connections", tags=["connections"])
api_router.include_router(profiles.router, prefix="/profiles", tags=["profiles"])

