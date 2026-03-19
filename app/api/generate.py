from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.models import Task, Document, Project
from app.services.ai_service import ai_service
from pydantic import BaseModel
import uuid

router = APIRouter(prefix="/generate", tags=["generate"])

class GenerateRequest(BaseModel):
    project_id: int
    document_id: int
    count: int = 10
    test_type: str = "mixed" # functional, boundary, abnormal, mixed
    generate_automation: bool = False # 新增：是否同步生成 UI 自动化脚本

@router.post("/")
async def start_generation_task(
    request: GenerateRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    # Verify project and document
    project = db.query(Project).filter(Project.id == request.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    document = db.query(Document).filter(Document.id == request.document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Create task record
    task_id = str(uuid.uuid4())
    task = Task(
        id=task_id,
        project_id=request.project_id,
        document_id=request.document_id,
        status='pending',
        progress=0
    )
    db.add(task)
    db.commit()

    # Start background task
    background_tasks.add_task(
        ai_service.generate_test_cases_task, 
        task_id, 
        request.count, 
        request.test_type,
        request.generate_automation # 传递新参数
    )

    return {"task_id": task_id}

@router.post("/automation/{case_id}")
async def start_single_automation_task(
    case_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    # 针对已有的单个用例生成自动化脚本
    test_case = db.query(TestCase).filter(TestCase.id == case_id).first()
    if not test_case:
        raise HTTPException(status_code=404, detail="Test case not found")
    
    task_id = str(uuid.uuid4())
    # 这里可以创建一个虚拟任务或复用任务表来追踪进度
    task = Task(
        id=task_id,
        project_id=test_case.project_id,
        document_id=None, # 单条脚本生成不依赖文档
        status='pending',
        progress=0
    )
    db.add(task)
    db.commit()
    
    background_tasks.add_task(
        ai_service.generate_single_automation_task,
        task_id,
        case_id
    )
    
    return {"task_id": task_id}

@router.get("/tasks/{id}")
def get_task_status(id: str, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return {
        "id": task.id,
        "status": task.status,
        "progress": task.progress,
        "error_message": task.error_message
    }
