from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..schemas import ChatQuery, ChatResponse
from ..services.chat_service import get_ai_insights
from ..core.database import get_db
from ..models import DataQualityReport
from datetime import datetime

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("/query", response_model=ChatResponse)
async def query_chat(chat_query: ChatQuery, db: Session = Depends(get_db)):
    """Endpoint for natural language queries about data quality."""
    session_id = chat_query.session_id
    user_query = chat_query.query
    language = chat_query.language

    # Retrieve the latest analysis results for the session
    # This is a simplification; a real system might link sessions to specific uploads/reports
    # For now, let's assume we get the latest report overall or based on a specific upload ID passed in the query
    # Example: Get latest report
    latest_report = db.query(DataQualityReport).order_by(DataQualityReport.created_at.desc()).first()

    if not latest_report:
        return ChatResponse(
            session_id=session_id,
            response="No analysis data found to answer your query.",
            timestamp=datetime.now(),
            error="No data available"
        )

    analysis_results = latest_report.report_data

    # Get AI response
    ai_response = get_ai_insights(user_query, analysis_results, language)

    # In a real system, you'd store the chat history in the ChatSession table
    # For now, we just return the response
    return ChatResponse(
        session_id=session_id,
        response=ai_response,
        timestamp=datetime.now()
    )