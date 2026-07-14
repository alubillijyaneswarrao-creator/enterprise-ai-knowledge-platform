from typing import List
from fastapi import APIRouter, Depends, UploadFile, File, BackgroundTasks, HTTPException, status
from app.core.auth_deps import get_current_user, manager_required, employee_required
from app.core.dependencies import get_document_usecase
from app.application.usecases.document_usecase import DocumentUsecase
from app.infrastructure.database.models import User

router = APIRouter()

@router.post("/upload", status_code=status.HTTP_202_ACCEPTED)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(employee_required),
    usecase: DocumentUsecase = Depends(get_document_usecase)
):
    
    allowed_extensions = {".pdf", ".docx", ".xlsx", ".pptx", ".csv", ".png", ".jpg", ".jpeg"}
    import os
    _, ext = os.path.splitext(file.filename or "")
    if ext.lower() not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format. Supported extensions: {', '.join(allowed_extensions)}"
        )

    file_bytes = await file.read()
    file_size = len(file_bytes)
    
    doc = await usecase.ingest_document(
        file_bytes=file_bytes,
        file_name=file.filename,
        mime_type=file.content_type or "application/octet-stream",
        file_size=file_size,
        uploaded_by_id=current_user.id,
        background_tasks=background_tasks
    )
    
    return {
        "message": "Document uploaded successfully. Processing started in background.",
        "document_id": doc.id,
        "title": doc.title,
        "status": doc.status
    }

@router.get("/", response_model=List[dict])
async def list_documents(
    current_user: User = Depends(employee_required),
    usecase: DocumentUsecase = Depends(get_document_usecase)
):
    
    docs = await usecase.list_documents()
    return [
        {
            "id": doc.id,
            "title": doc.title,
            "file_size": doc.file_size,
            "status": doc.status,
            "error_message": doc.error_message,
            "uploaded_by_id": doc.uploaded_by_id,
            "created_at": doc.created_at
        }
        for doc in docs
    ]

@router.delete("/{doc_id}")
async def delete_document(
    doc_id: str,
    current_user: User = Depends(manager_required),
    usecase: DocumentUsecase = Depends(get_document_usecase)
):
    
    deleted = await usecase.delete_document(doc_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found or could not be deleted."
        )
    return {"message": "Document deleted successfully."}