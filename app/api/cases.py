from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import TestCase, Project
from pydantic import BaseModel
from fastapi.responses import FileResponse
import pandas as pd
import os
from datetime import datetime

router = APIRouter(tags=["cases"])

class TestCaseUpdate(BaseModel):
    title: str
    precondition: str
    steps: List[str]
    expected: str
    test_type: str

@router.get("/projects/{id}/cases")
def list_cases(
    id: int, 
    page: int = 1, 
    size: int = 10,
    db: Session = Depends(get_db)
):
    offset = (page - 1) * size
    total = db.query(TestCase).filter(TestCase.project_id == id).count()
    cases = db.query(TestCase).filter(TestCase.project_id == id).offset(offset).limit(size).all()
    
    return {
        "total": total,
        "items": cases,
        "page": page,
        "size": size
    }

@router.put("/cases/{id}")
def update_case(id: int, case: TestCaseUpdate, db: Session = Depends(get_db)):
    db_case = db.query(TestCase).filter(TestCase.id == id).first()
    if not db_case:
        raise HTTPException(status_code=404, detail="Test case not found")
    
    db_case.title = case.title
    db_case.precondition = case.precondition
    db_case.steps = case.steps
    db_case.expected = case.expected
    db_case.test_type = case.test_type
    
    db.commit()
    db.refresh(db_case)
    return db_case

@router.delete("/cases/{id}")
def delete_case(id: int, db: Session = Depends(get_db)):
    db_case = db.query(TestCase).filter(TestCase.id == id).first()
    if not db_case:
        raise HTTPException(status_code=404, detail="Test case not found")
    db.delete(db_case)
    db.commit()
    return {"message": "Test case deleted"}

@router.get("/projects/{id}/export")
def export_cases(id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    cases = db.query(TestCase).filter(TestCase.project_id == id).all()
    
    data = []
    for c in cases:
        data.append({
            "用例编号": c.case_id,
            "标题": c.title,
            "前置条件": c.precondition,
            "测试步骤": "\n".join([f"{i+1}. {s}" for i, s in enumerate(c.steps)]),
            "预期结果": c.expected,
            "测试类型": c.test_type,
            "创建时间": c.created_at.strftime("%Y-%m-%d %H:%M:%S")
        })
    
    df = pd.DataFrame(data)
    
    export_dir = "exports"
    if not os.path.exists(export_dir):
        os.makedirs(export_dir)
        
    filename = f"project_{id}_cases_{datetime.now().strftime('%Y%md_%H%M%S')}.xlsx"
    file_path = os.path.join(export_dir, filename)
    
    df.to_excel(file_path, index=False)
    
    return FileResponse(
        file_path, 
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=f"{project.name}_测试用例.xlsx"
    )
