from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from src.routers.audit import router as audit_router

app = FastAPI(
    title="Page Pulse",
    description="An SEO and performance auditing utility."
)

# Register routers
app.include_router(audit_router, prefix="/api")

# Serve the frontend static files at the root
app.mount("/", StaticFiles(directory="public", html=True), name="public")
