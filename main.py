from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uuid
import os
import logging
from typing import Dict, Any
# Lazy import for heavy components
def get_process_document():
    from hybrid_engine import process_document
    return process_document
import json
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Pydantic models
class QuestionRequest(BaseModel):
    question: str
    document_data: Dict[str, Any]

# Initialize FastAPI app
app = FastAPI(
    title="FIR Document Extraction System",
    description="Open-source system for extracting structured data from FIR (First Information Report) documents",
    version="1.0.0"
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Training data storage - load from file if exists
training_data = []
try:
    with open("training_data/training_log.json", "r", encoding="utf-8") as f:
        training_data = json.load(f)
except (FileNotFoundError, json.JSONDecodeError):
    training_data = []
    logger.info("No existing training data found, starting fresh")

# Supported file extensions
SUPPORTED_EXTENSIONS = {'.pdf', '.png', '.jpg', '.jpeg', '.tiff', '.bmp'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

async def save_temp_file(file: UploadFile) -> str:
    """Save uploaded file temporarily for processing"""
    try:
        # Validate file extension
        file_extension = os.path.splitext(file.filename)[1].lower()
        if file_extension not in SUPPORTED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file format. Supported formats: {', '.join(SUPPORTED_EXTENSIONS)}"
            )
        
        # Generate unique filename
        unique_filename = f"temp_{uuid.uuid4()}{file_extension}"
        
        # Read and validate file size
        content = await file.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size: {MAX_FILE_SIZE // (1024*1024)}MB"
            )
        
        # Save file
        with open(unique_filename, "wb") as f:
            f.write(content)
        
        logger.info(f"Saved temporary file: {unique_filename}")
        return unique_filename
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to save temporary file: {e}")
        raise HTTPException(status_code=500, detail="Failed to save uploaded file")

def cleanup_temp_file(file_path: str):
    """Clean up temporary file"""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"Cleaned up temporary file: {file_path}")
    except Exception as e:
        logger.warning(f"Failed to cleanup temporary file {file_path}: {e}")

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main web interface"""
    try:
        with open("static/index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Frontend not found</h1><p>Please ensure static/index.html exists</p>")

@app.get("/api")
async def api_info():
    """API information endpoint"""
    return {
        "message": "FIR Document Extraction API",
        "version": "1.0.0",
        "description": "Upload FIR documents to extract structured data",
        "endpoints": {
            "extract": "POST /extract - Extract data from FIR document",
            "train": "POST /train - Add document to training dataset",
            "ask": "POST /ask - Ask questions about extracted document",
            "health": "GET /health - Health check",
            "docs": "GET /docs - API documentation"
        }
    }

@app.get("/health")
async def health_check():
    """Basic health check endpoint - always responds"""
    return {
        "status": "healthy",
        "message": "FIR extraction service is running",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.get("/ready")
async def readiness_check():
    """Readiness check - tests if server can handle requests"""
    try:
        # Basic check - just verify imports work
        import os
        import sys

        return {
            "status": "ready",
            "message": "Server is ready to handle requests",
            "components": {
                "ocr_engine": "lazy-loaded",
                "nlp_engine": "lazy-loaded",
                "extraction_method": "Hybrid (Rules + NLP)"
            },
            "memory_info": f"Python {sys.version.split()[0]}"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Server error: {str(e)}",
            "components": {
                "ocr_engine": "error",
                "nlp_engine": "error",
                "extraction_method": "Hybrid (Rules + NLP)"
            }
        }

@app.post("/extract")
async def extract_fir_data(file: UploadFile = File(...)):
    """
    Extract structured data from FIR document
    
    Supports: PDF, PNG, JPG, JPEG, TIFF, BMP
    Returns: Structured FIR data with confidence scores and analysis
    """
    temp_file_path = None
    
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        logger.info(f"Processing file: {file.filename}")
        
        # Save temporary file
        temp_file_path = await save_temp_file(file)
        
        # Process document (lazy import)
        process_func = get_process_document()
        result = process_func(temp_file_path)
        
        # Add metadata
        result["metadata"]["original_filename"] = file.filename
        result["metadata"]["file_size"] = os.path.getsize(temp_file_path)
        
        logger.info(f"Successfully processed {file.filename}")
        
        return JSONResponse(
            content=result,
            status_code=200
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Extraction failed for {file.filename}: {e}")
        return JSONResponse(
            content={
                "success": False,
                "error": f"Extraction failed: {str(e)}",
                "filename": file.filename if file.filename else "unknown"
            },
            status_code=500
        )
    
    finally:
        # Always cleanup temporary file
        if temp_file_path:
            cleanup_temp_file(temp_file_path)

@app.post("/extract/batch")
async def extract_batch_fir_data(files: list[UploadFile] = File(...)):
    """
    Extract data from multiple FIR documents
    
    Returns: Array of extraction results
    """
    if len(files) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 files allowed per batch")
    
    results = []
    
    for file in files:
        temp_file_path = None
        try:
            # Process each file
            temp_file_path = await save_temp_file(file)
            process_func = get_process_document()
            result = process_func(temp_file_path)
            result["metadata"]["original_filename"] = file.filename
            results.append(result)
            
        except Exception as e:
            logger.error(f"Failed to process {file.filename}: {e}")
            results.append({
                "success": False,
                "error": str(e),
                "filename": file.filename
            })
        
        finally:
            if temp_file_path:
                cleanup_temp_file(temp_file_path)
    
    return JSONResponse(
        content={
            "batch_results": results,
            "total_files": len(files),
            "successful_extractions": sum(1 for r in results if r.get("success", False))
        },
        status_code=200
    )

@app.get("/supported-formats")
async def get_supported_formats():
    """Get list of supported file formats"""
    return {
        "supported_formats": list(SUPPORTED_EXTENSIONS),
        "max_file_size_mb": MAX_FILE_SIZE // (1024 * 1024),
        "description": "Supported document formats for FIR extraction"
    }

@app.post("/train")
async def train_model(file: UploadFile = File(...)):
    """
    Process document and add to training dataset for model improvement
    """
    temp_file_path = None
    
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are supported for training")
        
        logger.info(f"Processing training document: {file.filename}")
        
        # Save temporary file
        temp_file_path = await save_temp_file(file)
        
        # Process document using the actual extraction pipeline
        start_time = datetime.now()
        process_func = get_process_document()
        result = process_func(temp_file_path)
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Store training data with actual extraction results
        training_entry = {
            "document_id": str(uuid.uuid4()),
            "filename": file.filename,
            "timestamp": datetime.now().isoformat(),
            "extracted_data": result,
            "file_size": os.path.getsize(temp_file_path),
            "processing_time": processing_time
        }
        
        training_data.append(training_entry)
        
        # Save training data to file
        os.makedirs("training_data", exist_ok=True)
        with open("training_data/training_log.json", "w", encoding="utf-8") as f:
            json.dump(training_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Successfully processed and added training document: {file.filename}")
        
        # Return the actual extraction results, not static response
        return JSONResponse(
            content={
                "success": True,
                "message": "Document processed and added to training dataset",
                "document_id": training_entry["document_id"],
                "total_documents": len(training_data),
                "processing_time": processing_time,
                "extraction_results": result  # Return actual extraction results
            },
            status_code=200
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Training failed for {file.filename}: {e}")
        return JSONResponse(
            content={
                "success": False,
                "error": f"Training failed: {str(e)}",
                "filename": file.filename if file.filename else "unknown"
            },
            status_code=500
        )
    
    finally:
        # Always cleanup temporary file
        if temp_file_path:
            cleanup_temp_file(temp_file_path)

@app.post("/ask")
async def ask_question(request: QuestionRequest):
    """
    Answer questions about the extracted FIR document
    """
    try:
        question = request.question.lower().strip()
        document_data = request.document_data
        
        if not question:
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        if not document_data or not document_data.get("success"):
            raise HTTPException(status_code=400, detail="No valid document data provided")
        
        logger.info(f"Processing question: {question}")
        
        # Extract relevant information from the document
        fir_data = document_data.get("fir_data", {})
        analysis = document_data.get("analysis", {})
        
        # Simple rule-based Q&A system
        answer = generate_answer(question, fir_data, analysis)
        
        return JSONResponse(
            content={
                "success": True,
                "question": request.question,
                "answer": answer,
                "confidence": 0.8  # Placeholder confidence score
            },
            status_code=200
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Question processing failed: {e}")
        return JSONResponse(
            content={
                "success": False,
                "error": f"Failed to process question: {str(e)}"
            },
            status_code=500
        )

def generate_answer(question: str, fir_data: Dict[str, Any], analysis: Dict[str, Any]) -> str:
    """Generate answer based on extracted FIR data"""
    
    # Basic information queries
    if any(word in question for word in ["fir number", "fir no", "number"]):
        fir_no = fir_data.get("basic_information", {}).get("fir_no")
        return f"The FIR number is {fir_no}." if fir_no else "FIR number not found in the document."
    
    if any(word in question for word in ["date", "when", "time"]):
        fir_date = fir_data.get("basic_information", {}).get("fir_date")
        fir_time = fir_data.get("basic_information", {}).get("fir_time")
        if fir_date:
            time_part = f" at {fir_time}" if fir_time else ""
            return f"The FIR was filed on {fir_date}{time_part}."
        return "FIR date not found in the document."
    
    if any(word in question for word in ["police station", "station", "ps"]):
        station = fir_data.get("basic_information", {}).get("police_station")
        return f"The police station is {station}." if station else "Police station not found in the document."
    
    if any(word in question for word in ["district", "location"]):
        district = fir_data.get("basic_information", {}).get("district")
        return f"The district is {district}." if district else "District not found in the document."
    
    # Complainant queries
    if any(word in question for word in ["complainant", "who filed", "name"]):
        name = fir_data.get("complainant_details", {}).get("name")
        return f"The complainant is {name}." if name else "Complainant name not found in the document."
    
    if any(word in question for word in ["phone", "contact", "mobile"]):
        phone = fir_data.get("complainant_details", {}).get("phone")
        return f"The complainant's phone number is {phone}." if phone else "Phone number not found in the document."
    
    if any(word in question for word in ["address", "where does", "live"]):
        address = fir_data.get("complainant_details", {}).get("address")
        if address:
            # Truncate long addresses
            short_address = address[:100] + "..." if len(address) > 100 else address
            return f"The complainant's address is: {short_address}"
        return "Address not found in the document."
    
    # Legal sections queries
    if any(word in question for word in ["section", "act", "law", "legal"]):
        sections = fir_data.get("legal_sections", {}).get("acts_and_sections", [])
        if sections:
            section_list = [f"Section {s.get('section')} of {s.get('act')}" for s in sections if s.get('section')]
            return f"The legal sections are: {', '.join(section_list)}."
        return "Legal sections not found in the document."
    
    # Accused queries
    if any(word in question for word in ["accused", "suspect", "criminal"]):
        accused = fir_data.get("accused_information", {}).get("accused_details", [])
        if accused:
            names = [acc.get("name") for acc in accused if acc.get("name")]
            if names:
                return f"The accused are: {', '.join(names)}."
        return "Accused information not found in the document."
    
    # Summary queries
    if any(word in question for word in ["summary", "what happened", "incident", "case"]):
        summary = analysis.get("incident_summary")
        if summary:
            # Truncate long summaries
            short_summary = summary[:300] + "..." if len(summary) > 300 else summary
            return f"Here's a summary of the incident: {short_summary}"
        return "Incident summary not available."
    
    # Default response
    return "I'm sorry, I couldn't find specific information to answer your question. You can ask about FIR number, date, complainant details, accused information, legal sections, or request a summary of the incident."

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "message": "An unexpected error occurred during processing"
        }
    )

if __name__ == "__main__":
    import uvicorn
    import os

    # Get port from environment (Render sets this)
    port = int(os.environ.get("PORT", 8000))

    # Run the application
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=False,  # Disable reload in production
        log_level="info",
        access_log=True,
        workers=1,  # Single worker for free tier
        # Add timeout settings for production
        timeout_keep_alive=30,
        # Limit concurrent connections to prevent memory issues
        limit_concurrency=5,
        limit_max_requests=50
    )
