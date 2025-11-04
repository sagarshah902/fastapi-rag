from fastapi import APIRouter, HTTPException
from ..schemas.schemas import ChatRequest, BookingIn
from ..services.rag import retrieve_documents, build_prompt, call_llm, add_message_to_session, get_session_history
from ..db.db import get_session
from ..db.models import Booking
from ..core.logger import logger

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("/query")
def query_chat(req: ChatRequest):
    session_id = req.session_id or "anon"

    try:
       
        history = get_session_history(session_id)
    except Exception as e:
        logger.error(f"Failed to get session history: {e}")
        history = [] 

    try:
        
        docs = retrieve_documents(req.query, top_k=req.top_k or 4)
    except Exception as e:
        logger.error(f"Failed to retrieve documents: {e}")
        docs = [] 

    try:
        
        prompt = build_prompt(req.query, docs, history)
    except Exception as e:
        logger.error(f"Failed to build prompt: {e}")
        raise HTTPException(status_code=500, detail="Error building prompt")

    try:
        
        answer = call_llm(prompt)
    except Exception as e:
        logger.error(f"Failed to call LLM: {e}")
        raise HTTPException(status_code=500, detail="Error generating response")

    try:
        
        add_message_to_session(session_id, "user", req.query)
        add_message_to_session(session_id, "assistant", answer)
    except Exception as e:
        logger.warning(f"Failed to save session messages: {e}")

    return {"answer": answer, "docs": docs}


@router.post("/book", status_code=201)
def book_interview(booking: BookingIn):
    try:
        session = get_session()
        b = Booking(
            name=booking.name,
            email=booking.email,
            date=booking.date,
            time=booking.time
        )
        session.add(b)
        session.commit()
        session.refresh(b)
        return {"status": "booked", "booking_id": b.id}
    except Exception as e:
        logger.error(f"Failed to book interview: {e}")
        raise HTTPException(status_code=500, detail="Booking failed")
