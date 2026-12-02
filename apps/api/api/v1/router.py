from fastapi import APIRouter

from apps.api.api.v1.routes import (
    documents,
    health,
    jobs,
    playbook,
    queries,
    redlines,
    reports,
)

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(documents.router)
api_router.include_router(queries.router)
api_router.include_router(reports.router)
api_router.include_router(playbook.router)
api_router.include_router(redlines.router)
api_router.include_router(jobs.router)
