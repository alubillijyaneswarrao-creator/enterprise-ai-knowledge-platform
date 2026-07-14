import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from app.core.auth_deps import get_current_user, employee_required
from app.core.dependencies import get_conversation_repository, get_manager_agent, get_audit_log_repository
from app.domain.repositories.conversation import IConversationRepository
from app.domain.repositories.audit_log import IAuditLogRepository
from app.application.agents.manager_agent import ManagerAgent
from app.infrastructure.database.models import User, Conversation, Message, AuditLog

router = APIRouter()

@router.post("/conversations", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    title: str = "New Chat",
    current_user: User = Depends(employee_required),
    conv_repo: IConversationRepository = Depends(get_conversation_repository)
):
    
    new_conv = Conversation(
        id=str(uuid.uuid4()),
        title=title,
        user_id=current_user.id
    )
    await conv_repo.create(new_conv)
    return {"id": new_conv.id, "title": new_conv.title, "created_at": new_conv.created_at}

@router.get("/conversations", response_model=List[dict])
async def list_conversations(
    current_user: User = Depends(employee_required),
    conv_repo: IConversationRepository = Depends(get_conversation_repository)
):
    
    convs = await conv_repo.get_user_conversations(current_user.id)
    return [
        {"id": c.id, "title": c.title, "created_at": c.created_at, "updated_at": c.updated_at}
        for c in convs
    ]

@router.get("/conversations/{conv_id}/messages", response_model=List[dict])
async def get_messages(
    conv_id: str,
    current_user: User = Depends(employee_required),
    conv_repo: IConversationRepository = Depends(get_conversation_repository)
):
    
    conv = await conv_repo.get_by_id(conv_id)
    if not conv or conv.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Conversation not found.")
        
    messages = await conv_repo.get_messages(conv_id)
    return [
        {
            "id": m.id,
            "sender": m.sender,
            "content": m.content,
            "citations": m.citations,
            "latency_ms": m.latency_ms,
            "created_at": m.created_at
        }
        for m in messages
    ]

@router.post("/conversations/{conv_id}/query", response_model=dict)
async def run_query(
    conv_id: str,
    query: str,
    current_user: User = Depends(employee_required),
    conv_repo: IConversationRepository = Depends(get_conversation_repository),
    manager_agent: ManagerAgent = Depends(get_manager_agent),
    audit_repo: IAuditLogRepository = Depends(get_audit_log_repository)
):
    
    conv = await conv_repo.get_by_id(conv_id)
    if not conv or conv.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Conversation not found.")
        
    user_msg = Message(
        id=str(uuid.uuid4()),
        conversation_id=conv_id,
        sender="user",
        content=query
    )
    await conv_repo.add_message(user_msg)
    
    agent_context = {
        "user_id": current_user.id,
        "user_role": current_user.role
    }
    
    agent_result = await manager_agent.run(query, agent_context)
    agent_output = agent_result["output"]
    citations = agent_result.get("citations", [])
    telemetry = agent_result.get("artifacts", {})
    
    assistant_msg = Message(
        id=str(uuid.uuid4()),
        conversation_id=conv_id,
        sender="assistant",
        content=agent_output,
        citations=citations,
        latency_ms=telemetry.get("latency_ms"),
        token_count=telemetry.get("token_count"),
        cost=telemetry.get("cost")
    )
    await conv_repo.add_message(assistant_msg)
    
    audit_log = AuditLog(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        action="SUBMIT_CHAT_QUERY",
        resource=conv_id,
        details=f"Query: '{query[:40]}...'. Subtasks latency: {telemetry.get('latency_ms')}ms"
    )
    await audit_repo.log(audit_log)
    
    return {
        "user_message": {
            "id": user_msg.id,
            "content": query,
            "created_at": user_msg.created_at
        },
        "agent_response": {
            "id": assistant_msg.id,
            "content": assistant_msg.content,
            "citations": assistant_msg.citations,
            "latency_ms": assistant_msg.latency_ms,
            "created_at": assistant_msg.created_at
        }
    }

@router.delete("/conversations/{conv_id}")
async def delete_conversation(
    conv_id: str,
    current_user: User = Depends(employee_required),
    conv_repo: IConversationRepository = Depends(get_conversation_repository)
):
    
    conv = await conv_repo.get_by_id(conv_id)
    if not conv or conv.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Conversation not found.")
        
    await conv_repo.delete(conv_id)
    return {"message": "Conversation deleted successfully."}