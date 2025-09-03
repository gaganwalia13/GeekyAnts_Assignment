import os
import re
from typing import List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from app.models import Employee, SearchFilters
from app.database import EmployeeDatabase

class RAGEngine:
    def __init__(self, db: EmployeeDatabase):
        self.db = db
        self.vectorizer = TfidfVectorizer(stop_words='english', lowercase=True)
        self._build_employee_corpus()
    
    def _build_employee_corpus(self):
        """Build text corpus for each employee for similarity search"""
        employees = self.db.get_all_employees()
        self.employee_texts = []
        
        for emp in employees:
            text = f"{emp.name} {' '.join(emp.skills)} {' '.join(emp.projects)} {emp.availability}"
            self.employee_texts.append(text)
        
        if self.employee_texts:
            self.tfidf_matrix = self.vectorizer.fit_transform(self.employee_texts)
    
    def _is_valid_hr_query(self, query: str) -> bool:
        """Check if query is relevant to HR/employee search"""
        hr_keywords = [
            'developer', 'engineer', 'employee', 'staff', 'team', 'person', 'people',
            'experience', 'skill', 'project', 'available', 'find', 'search', 'show',
            'python', 'java', 'react', 'angular', 'aws', 'docker', 'sql', 'javascript',
            'frontend', 'backend', 'fullstack', 'mobile', 'web', 'healthcare', 'fintech',
            'years', 'yoe', 'candidate', 'talent', 'resource', 'hire', 'suggest'
        ]
        
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in hr_keywords)
    
    def _extract_query_intent(self, query: str) -> SearchFilters:
        """Extract search intent from natural language query"""
        query_lower = query.lower()
        
        skills = []
        skill_patterns = [
            r'\b(python|java|javascript|react|angular|vue|node\.?js|docker|aws|azure|kubernetes|sql|postgresql|mongodb)\b',
            r'\b(machine learning|ai|tensorflow|pytorch|html|css|typescript|c\#|c\+\+|go|rust|php|ruby|scala|kotlin|swift)\b',
            r'\b(flutter|react native|scikit-learn|pandas|numpy|spring|django|flask|express)\b'
        ]
        
        for pattern in skill_patterns:
            matches = re.findall(pattern, query_lower, re.IGNORECASE)
            skills.extend(matches)
        
        experience_patterns = [
            r'(\d+)\+\s*(?:years?|yoe)',  
            r'(\d+)\s*\+\s*years?',      
            r'(\d+)\s*years?\s*experience',  
            r'(\d+)\s*yoe'               
        ]
        
        min_experience = None
        for pattern in experience_patterns:
            match = re.search(pattern, query_lower)
            if match:
                min_experience = int(match.group(1))
                break
        
        availability = None
        if 'available' in query_lower and 'not available' not in query_lower:
            availability = 'available'
        
        projects = []
        project_keywords = ['healthcare', 'ecommerce', 'e-commerce', 'banking', 'fintech', 'mobile', 'web']
        for keyword in project_keywords:
            if keyword in query_lower:
                projects.append(keyword)
        
        return SearchFilters(
            skills=skills if skills else None,
            min_experience=min_experience,
            availability=availability,
            projects=projects if projects else None
        )
    
    def _similarity_search(self, query: str, top_k: int = 10) -> List[Employee]:
        """Find employees using TF-IDF similarity"""
        if not hasattr(self, 'tfidf_matrix'):
            return []
        
        query_vector = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
        
        top_indices = np.argsort(similarities)[::-1][:top_k]
        employees = self.db.get_all_employees()
        
        return [employees[i] for i in top_indices if similarities[i] > 0.05]
    
    def _generate_response(self, query: str, matched_employees: List[Employee]) -> str:
        """Generate natural language response"""
        if not matched_employees:
            return "I couldn't find any employees matching your specific requirements. Please try refining your search with different skills or criteria."
        
        return self._template_response(query, matched_employees)
    
    def _template_response(self, query: str, matched_employees: List[Employee]) -> str:
        """Generate template-based response with accurate count"""
        count = len(matched_employees)
        
        if count == 1:
            emp = matched_employees[0]
            return f"""I found 1 perfect match for your query!

**{emp.name}** - {emp.experience_years} years of experience
Skills: {', '.join(emp.skills[:5])}
Recent projects: {', '.join(emp.projects[:2])}
Status: {emp.availability}"""
        
        display_count = min(5, count)
        response = f"I found {count} candidate{'s' if count > 1 else ''} for your query:\n\n"
        
        for i, emp in enumerate(matched_employees[:display_count], 1):
            response += f"""**{i}. {emp.name}** - {emp.experience_years} years experience
   Skills: {', '.join(emp.skills[:4])}
   Status: {emp.availability}

"""
        
        if count > display_count:
            response += f"... and {count - display_count} more candidates shown below.\n"
        
        return response.strip()
    
    def process_query(self, query: str) -> Tuple[str, List[Employee]]:
        """Main method to process user query and return response"""
        if not self._is_valid_hr_query(query):
            return (
                "Hey I'm designed to help you find employees and candidates based on their skills, experience, and projects. "
                "Try searching for things like 'Python developers', 'React engineers with 3+ years experience', or 'available healthcare project specialists'.",
                []
            )
        
        filters = self._extract_query_intent(query)
        
        filtered_candidates = self.db.search_employees(filters)
        
        if filters.skills or filters.min_experience or filters.projects:
            primary_results = filtered_candidates
            
            if len(primary_results) < 3:
                similarity_candidates = self._similarity_search(query)
                
                all_candidates = primary_results.copy()
                seen_ids = {emp.id for emp in primary_results}
                
                for emp in similarity_candidates:
                    if emp.id not in seen_ids and len(all_candidates) < 10:
                        all_candidates.append(emp)
                        seen_ids.add(emp.id)
            else:
                all_candidates = primary_results
        else:
            similarity_candidates = self._similarity_search(query)
            all_candidates = similarity_candidates[:10]
        
        response_text = self._generate_response(query, all_candidates)
        
        return response_text, all_candidates