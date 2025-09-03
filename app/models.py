from pydantic import BaseModel
from typing import List, Optional

class Employee(BaseModel):
    id: int
    name: str
    skills: List[str]
    experience_years: int
    projects: List[str]
    availability: str

class ChatQuery(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    matched_employees: List[Employee]
    
class SearchFilters(BaseModel):
    skills: Optional[List[str]] = None
    min_experience: Optional[int] = None
    availability: Optional[str] = None
    projects: Optional[List[str]] = None