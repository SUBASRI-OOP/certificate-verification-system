from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import io
import sys
import os

# Add parent directory to path to import blockchain module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.tamper_detector import get_tamper_detector
from blockchain.contract_manager import get_contract_manager

app = FastAPI(title="Certificate Verify API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    # Initialize the blockchain contract manager and tamper detector during startup
    print("Initializing Smart Contract and Tamper Detector...")
    get_contract_manager()
    get_tamper_detector()
    print("Initialization complete.")

@app.post("/verify")
async def verify_certificate(file: UploadFile = File(...)):
    if not file:
        raise HTTPException(status_code=400, detail="No file provided")

    file_bytes = await file.read()
    
    # 1. Check for tampering
    detector = get_tamper_detector()
    print(f"\nIncoming Verification Request - File: {file.filename}")
    result = detector.verify(file_bytes)
    
    doc_hash = result["doc_hash"]
    print(f"Computed Document Hash: {doc_hash}")
    
    # If tampered, return immediately
    if result["is_tampered"]:
        return {
            "status": "Tampered",
            "reason": result["reason"],
            "hash": doc_hash
        }
        
    # 2. Check blockchain for the hash
    contract_manager = get_contract_manager()
    is_verified = contract_manager.verify_hash(doc_hash)
    
    if is_verified:
        return {
            "status": "Original and Verified",
            "reason": "Hash found in blockchain. Document is authentic.",
            "hash": doc_hash
        }
    else:
        return {
            "status": "Original but not verified",
            "reason": "Document is not tampered, but its hash is not stored in our blockchain registry.",
            "hash": doc_hash
        }

@app.post("/store")
async def store_certificate(file: UploadFile = File(...)):
    """
    Endpoint for a trusted authority to store a new certificate.
    """
    if not file:
        raise HTTPException(status_code=400, detail="No file provided")

    file_bytes = await file.read()
    
    detector = get_tamper_detector()
    doc_hash = detector.get_document_hash(file_bytes)
    print(f"\nIncoming Registration Request - File: {file.filename}")
    print(f"Computed Document Hash: {doc_hash}")
    
    contract_manager = get_contract_manager()
    
    # Check if already exists
    if contract_manager.verify_hash(doc_hash):
        return {"message": "Certificate already registered.", "hash": doc_hash}
        
    success = contract_manager.register_hash(doc_hash)
    if success:
        return {"message": "Certificate successfully registered on blockchain.", "hash": doc_hash}
    else:
        raise HTTPException(status_code=500, detail="Failed to register certificate on blockchain.")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
