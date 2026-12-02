from fastapi import APIRouter
from apps.api.api.v1.routes import health
from apps.api.api.v1.routes import documents
from apps.api.api.v1.routes import queries
from apps.api.api.v1.routes import reports
from apps.api.api.v1.routes import playbook

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(documents.router)
api_router.include_router(queries.router)
api_router.include_router(reports.router)
api_router.include_router(playbook.router)
