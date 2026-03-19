from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.models import Project, TestCase
from pydantic import BaseModel
from sqlalchemy import func

router = APIRouter(prefix="/projects", tags=["projects"])

class ProjectCreate(BaseModel):
    name: str
    description: str = ""

class ProjectOut(BaseModel):
    id: int
    name: str
    description: str
    case_count: int = 0
    
    class Config:
        orm_mode = True

@router.post("/", response_model=ProjectOut)
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    db_project = Project(name=project.name, description=project.description)
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@router.get("/", response_model=List[ProjectOut])
def list_projects(db: Session = Depends(get_db)):
    # Subquery to count test cases
    case_counts = db.query(
        TestCase.project_id, 
        func.count(TestCase.id).label('case_count')
    ).group_by(TestCase.project_id).subquery()

    projects = db.query(Project, case_counts.c.case_count).outerjoin(
        case_counts, Project.id == case_counts.c.project_id
    ).all()
    
    result = []
    for p, count in projects:
        p_dict = p.__dict__.copy()
        p_dict['case_count'] = count or 0
        result.append(p_dict)
    return result

@router.delete("/{id}")
def delete_project(id: int, db: Session = Depends(get_db)):
    db_project = db.query(Project).filter(Project.id == id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(db_project)
    db.commit()
    return {"message": "Project deleted successfully"}
