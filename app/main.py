from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os

from app.models import ChatQuery, ChatResponse, Employee, SearchFilters
from app.database import EmployeeDatabase
from app.rag_engine import RAGEngine

app = FastAPI(title="HR Resource Query Chatbot", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

db = EmployeeDatabase()
rag_engine = RAGEngine(db)

@app.get("/")
async def root():
    return {"message": "HR Resource Query Chatbot API", "version": "1.0.0"}

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(query: ChatQuery):
    """Process chat query and return AI-generated response with matched employees"""
    try:
        response_text, matched_employees = rag_engine.process_query(query.message)
        
        return ChatResponse(
            response=response_text,
            matched_employees=matched_employees
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.get("/employees/search")
async def search_employees(
    skills: str = None,
    min_experience: int = None,
    availability: str = None,
    projects: str = None
):
    """Search employees with specific filters"""
    try:
        filters = SearchFilters(
            skills=skills.split(",") if skills else None,
            min_experience=min_experience,
            availability=availability,
            projects=projects.split(",") if projects else None
        )
        
        results = db.search_employees(filters)
        return {"employees": results, "count": len(results)}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching employees: {str(e)}")

@app.get("/employees")
async def get_all_employees():
    """Get all employees"""
    employees = db.get_all_employees()
    return {"employees": employees, "count": len(employees)}

@app.get("/employees/{employee_id}")
async def get_employee(employee_id: int):
    """Get employee by ID"""
    employee = db.get_employee_by_id(employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "employees_loaded": len(db.get_all_employees())}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)