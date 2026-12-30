from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from app.core.exception_handlers import (
    http_exception_handler,
    validation_exception_handler,
    unhandled_exception_handler,
)

from app.settings import settings
from app.api.auth.views import router as auth_router
from app.api.email_verification.views import (
    router as email_verification_router,
)
from app.api.divisions.views import router as divisions_router
from app.api.role_requests.views import router as role_requests_router
from app.api.roles.views import router as roles_router
from app.api.users.views import router as users_router
from app.api.permissions.views import router as permissions_router
from app.api.master_data.views import router as master_data_router
from app.api.products.views import router as products_router
from app.api.tech_stacks.views import router as tech_stacks_router
from app.api.partners.views import router as partners_router
from app.api.projects.views import router as projects_router
from app.api.dashboard.views import router as dashboard_router
from app.api.project_import.views import (
    router as project_import_router,
)
from app.api.customers.views import router as customers_router
from app.api.profile.views import router as profile_router
from app.api.partnerships.views import router as partnerships_router
from app.api.partnership_export.views import router as partnership_export_router
from app.api.profile_photo.views import router as profile_photo_router
from app.api.commercial_dashboard.views import router as commercial_dashboard_router
from app.api.engineering_dashboard.views import router as engineering_dashboard_router
from app.api.activities.views import router as activities_router

app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG,
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SESSION_SECRET_KEY,
    same_site="lax",
    https_only=False,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(
    HTTPException,
    http_exception_handler,
)
app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler,
)
app.add_exception_handler(
    Exception,
    unhandled_exception_handler,
)

app.include_router(
    auth_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    email_verification_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    divisions_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    role_requests_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    roles_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    users_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    permissions_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    master_data_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    products_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    tech_stacks_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    partners_router,
    prefix=settings.API_V1_PREFIX,
)
# Harus sebelum partnerships_router: "/partnerships/export" vs "/partnerships/{partnership_id}".
app.include_router(
    partnership_export_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    partnerships_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    projects_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    dashboard_router,
    prefix=settings.API_V1_PREFIX,
)

app.include_router(
    project_import_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    customers_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    profile_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    profile_photo_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    commercial_dashboard_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    engineering_dashboard_router,
    prefix=settings.API_V1_PREFIX,
)

app.include_router(
    activities_router,
    prefix=settings.API_V1_PREFIX,
)

@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
    }
