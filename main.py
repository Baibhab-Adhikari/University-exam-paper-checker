"""
FastAPI application entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import config
from utils.logger import logger
from routes import upload, evaluate

# Initialize FastAPI app
app = FastAPI(
    title="Answer Sheet Evaluation Backend",
    description="Backend system for evaluating handwritten answer sheets using OCR, NLP, and marking scheme matching",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(upload.router)
app.include_router(evaluate.router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Answer Sheet Evaluation Backend",
        "version": "1.0.0",
        "endpoints": {
            "upload_question": "/api/upload-question-paper",
            "upload_marking": "/api/upload-marking-scheme",
            "upload_answer": "/api/upload-answer-sheet",
            "evaluate": "/api/evaluate",
            "export": "/api/export/{evaluation_id}"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting Answer Sheet Evaluation Backend")
    uvicorn.run(app, host="0.0.0.0", port=8000)
