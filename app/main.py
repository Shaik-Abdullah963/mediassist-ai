"""
Main application module that sets up the FastAPI server with routes, middleware, and static file serving.
"""

from fastapi import FastAPI, Response, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from app.routes import search, history
import os
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI application
app = FastAPI()

# Configure Cross-Origin Resource Sharing (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Set up path configurations
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app_dir = os.path.join(BASE_DIR, "app")
logger.info(f"Base directory: {BASE_DIR}")
logger.info(f"App directory: {app_dir}")

# Configure static file serving
static_path = os.path.join(app_dir, "static")
logger.info(f"Static path: {static_path}")
if not os.path.exists(static_path):
    os.makedirs(static_path)
app.mount("/static", StaticFiles(directory=static_path), name="static")

# Register API routes
app.include_router(search.router, prefix="/api")
app.include_router(history.router, prefix="/api")

@app.get("/", response_class=HTMLResponse)
async def root():
    try:
        template_path = os.path.join(app_dir, "templates", "index.html")
        logger.info(f"Loading template from: {template_path}")
        
        if not os.path.exists(template_path):
            logger.error(f"Template file not found: {template_path}")
            raise HTTPException(status_code=404, detail="Template not found")
            
        with open(template_path, "r", encoding="utf-8") as f:
            html_content = f.read()
            
        logger.info("Successfully loaded index.html template")
        return HTMLResponse(content=html_content)
        
    except Exception as e:
        logger.error(f"Error serving index.html: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000)
