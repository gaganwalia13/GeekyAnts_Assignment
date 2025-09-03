import json
import os
from typing import List, Optional
from app.models import Employee, SearchFilters

class EmployeeDatabase:
    def __init__(self, data_file: str = "data/employees.json"):
        self.data_file = data_file
        self.employees = self._load_employees()
    
    def _load_employees(self) -> List[Employee]:
        """Load employees from JSON file"""
        try:
            with open(self.data_file, 'r') as f:
                data = json.load(f)
                return [Employee(**emp) for emp in data['employees']]
        except FileNotFoundError:
            print(f"Data file {self.data_file} not found")
            return []
    
    def get_all_employees(self) -> List[Employee]:
        """Get all employees"""
        return self.employees
    
    def get_employee_by_id(self, emp_id: int) -> Optional[Employee]:
        """Get employee by ID"""
        for emp in self.employees:
            if emp.id == emp_id:
                return emp
        return None
    
    def search_employees(self, filters: SearchFilters) -> List[Employee]:
        """Search employees based on filters"""
        results = self.employees.copy()
        
        if filters.skills:
            results = [emp for emp in results 
                      if any(skill.lower() in [s.lower() for s in emp.skills] 
                            for skill in filters.skills)]
        
        if filters.min_experience:
            results = [emp for emp in results 
                      if emp.experience_years >= filters.min_experience]
        
        if filters.availability:
            results = [emp for emp in results 
                      if emp.availability.lower() == filters.availability.lower()]
        
        if filters.projects:
            results = [emp for emp in results
                      if any(proj.lower() in [p.lower() for p in emp.projects]
                            for proj in filters.projects)]
        
        return results