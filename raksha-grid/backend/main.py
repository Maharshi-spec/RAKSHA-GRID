from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import models and database
from models import domain
from models.database import engine

# Import API router
from routes.api import api_router

# Create FastAPI app instance
app = FastAPI(
    title="RAKSHA-GRID Core",
    description="Urban Flooding & Hydrology Engine API",
    version="1.0.0"
)

# Add CORS middleware to allow React frontend (running on port 5173) to communicate with the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*"] ,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router)

# Create all tables on startup
@app.on_event("startup")
def startup_event():
    domain.Base.metadata.create_all(bind=engine)

@app.get("/api/health")
async def health_check():
    """
    Health check endpoint to verify API is running
    """
    return {"status": "healthy", "message": "RAKSHA-GRID Core API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)