from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import pandas as pd
import json
import os
import sqlite3
from sqlalchemy import create_engine, inspect, text
from pymongo import MongoClient

# Import the existing database handlers from db_handlers.py
try:
    from db_handlers import SQLIngestor, MongoIngestor
except ImportError as e:
    print(f"Warning: Could not import db_handlers.py: {e}")
    # Define fallbacks if needed, but since it exists, it should import fine

app = FastAPI(title="Vision-to-Database API Ingestor")

# Configure CORS so the React frontend can talk to the backend during dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # During development, allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ConnectionTestRequest(BaseModel):
    db_type: str  # "sql" or "mongo"
    connection_string: str
    mongo_db_name: Optional[str] = "attendance_db"

class IngestRequest(BaseModel):
    db_type: str  # "sql" or "mongo"
    connection_string: str
    mongo_db_name: Optional[str] = "attendance_db"
    table_name: str
    data: List[Dict[str, Any]]

@app.get("/api/health")
def health_check():
    return {"status": "healthy", "message": "FastAPI server is running!"}

@app.post("/api/test-db")
def test_database_connection(req: ConnectionTestRequest):
    """
    Tests connection to either a SQL database or MongoDB.
    """
    try:
        if req.db_type == "sql":
            ingestor = SQLIngestor(req.connection_string)
            success = ingestor.test_connection()
        elif req.db_type == "mongo":
            ingestor = MongoIngestor(req.connection_string, req.mongo_db_name)
            success = ingestor.test_connection()
        else:
            raise HTTPException(status_code=400, detail="Invalid database type. Choose 'sql' or 'mongo'.")

        if success:
            return {"success": True, "message": f"Connection to {req.db_type} verified successfully!"}
        else:
            return {"success": False, "message": f"Could not connect to {req.db_type}. Please verify connection settings."}
    except Exception as e:
        return {"success": False, "message": f"Connection Error: {str(e)}"}

@app.post("/api/ingest")
def ingest_data(req: IngestRequest):
    """
    Ingests JSON table rows into the selected database.
    """
    if not req.data:
        raise HTTPException(status_code=400, detail="No data provided to ingest.")
    
    try:
        # Convert list of dicts to DataFrame
        df = pd.DataFrame(req.data)
        
        if req.db_type == "sql":
            ingestor = SQLIngestor(req.connection_string)
            ingestor.ingest(df, req.table_name)
        elif req.db_type == "mongo":
            ingestor = MongoIngestor(req.connection_string, req.mongo_db_name)
            ingestor.ingest(df, req.table_name)
        else:
            raise HTTPException(status_code=400, detail="Invalid database type.")
            
        return {
            "success": True, 
            "message": f"Successfully ingested {len(df)} records into '{req.table_name}'."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")

@app.post("/api/vision-to-excel")
async def vision_to_excel(file: UploadFile = File(...)):
    """
    Mock endpoint for the picture -> excel part.
    This accepts an uploaded image (representing a scanned attendance sheet)
    and returns a structured JSON grid. Your friend will replace this
    logic with their CV/OCR model later.
    """
    # Log receipt of file
    print(f"Received image file for OCR: {file.filename}, content-type: {file.content_type}")
    
    # Simulate processing delay/success
    # In a real environment, your friend will do image parsing here (e.g. cv2, PyTesseract, or a local model)
    # and construct this structured table.
    
    headers = ["Date", "Student ID", "Student Name", "Status", "Remarks"]
    rows = [
        {"Date": "2026-06-14", "Student ID": "S101", "Student Name": "Arjun Sharma", "Status": "Present", "Remarks": "On Time"},
        {"Date": "2026-06-14", "Student ID": "S102", "Student Name": "Neha Gupta", "Status": "Present", "Remarks": "On Time"},
        {"Date": "2026-06-14", "Student ID": "S103", "Student Name": "Rohan Verma", "Status": "Absent", "Remarks": "Medical leave"},
        {"Date": "2026-06-14", "Student ID": "S104", "Student Name": "Sneha Patel", "Status": "Present", "Remarks": "Late 10 mins"},
        {"Date": "2026-06-14", "Student ID": "S105", "Student Name": "Aditya Rao", "Status": "Present", "Remarks": "On Time"},
        {"Date": "2026-06-14", "Student ID": "S106", "Student Name": "Pooja Hegde", "Status": "Present", "Remarks": "On Time"},
        {"Date": "2026-06-14", "Student ID": "S107", "Student Name": "Kabir Singh", "Status": "Absent", "Remarks": "Uninformed"},
        {"Date": "2026-06-14", "Student ID": "S108", "Student Name": "Rhea Kapoor", "Status": "Present", "Remarks": "On Time"}
    ]
    
    return {
        "success": True,
        "filename": file.filename,
        "message": "Image processed successfully (Simulated OCR)!",
        "headers": headers,
        "rows": rows
    }

@app.get("/api/explorer/tables")
def get_tables(
    db_type: str = Query(...), 
    connection_string: str = Query(...), 
    mongo_db_name: str = Query("attendance_db")
):
    """
    Fetches table/collection names in the database for the Explorer dashboard.
    """
    try:
        if db_type == "sql":
            # Strip connection string prefix if sqlite for direct connection checking
            engine = create_engine(connection_string)
            inspector = inspect(engine)
            tables = inspector.get_table_names()
            return {"success": True, "tables": tables}
            
        elif db_type == "mongo":
            client = MongoClient(connection_string, serverSelectionTimeoutMS=2000)
            db = client[mongo_db_name]
            collections = db.list_collection_names()
            # Filter out system collections
            collections = [c for c in collections if not c.startswith("system.")]
            return {"success": True, "tables": collections}
            
        else:
            return {"success": False, "error": "Invalid database type"}
    except Exception as e:
        return {"success": False, "error": str(e), "tables": []}

@app.get("/api/explorer/data")
def get_table_data(
    db_type: str = Query(...),
    connection_string: str = Query(...),
    table_name: str = Query(...),
    mongo_db_name: str = Query("attendance_db")
):
    """
    Fetches the actual contents of a table/collection (limited to 50 rows).
    """
    try:
        if db_type == "sql":
            engine = create_engine(connection_string)
            with engine.connect() as conn:
                # Execute standard SELECT query
                result = conn.execute(text(f"SELECT * FROM {table_name} LIMIT 50"))
                columns = list(result.keys())
                records = []
                for row in result.fetchall():
                    # Map row items to column keys
                    records.append(dict(zip(columns, row)))
                return {"success": True, "columns": columns, "records": records}
                
        elif db_type == "mongo":
            client = MongoClient(connection_string, serverSelectionTimeoutMS=2000)
            db = client[mongo_db_name]
            collection = db[table_name]
            
            cursor = collection.find().limit(50)
            records = []
            columns_set = set()
            
            for doc in cursor:
                # Convert MongoDB ObjectId to string so it can be JSON serialized
                if "_id" in doc:
                    doc["_id"] = str(doc["_id"])
                records.append(doc)
                for key in doc.keys():
                    columns_set.add(key)
            
            # Format columns list putting _id first
            columns = list(columns_set)
            if "_id" in columns:
                columns.remove("_id")
                columns = ["_id"] + columns
                
            return {"success": True, "columns": columns, "records": records}
            
        else:
            return {"success": False, "error": "Invalid database type"}
    except Exception as e:
        return {"success": False, "error": str(e), "columns": [], "records": []}

if __name__ == "__main__":
    import uvicorn
    # Start on port 8000
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
