from fastapi import APIRouter, HTTPException
from ..models.chat import ChatRequest, ChatResponse, Source
from ..services.rag_service import rag_service

router = APIRouter()

@router.post("/guidance", response_model=ChatResponse)
async def get_guidance(request: ChatRequest):
    try:
        context = rag_service.retrieve_context(request.message)
        response_text = rag_service.generate_response(request.message, context)
        
        return ChatResponse(
            response=response_text,
            sources=[Source(text=context, citation="General Knowledge")]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
