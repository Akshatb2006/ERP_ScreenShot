from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from app.db.session import get_db
from app.models.client_screen import ClientScreen
from app.schemas.screenshot import ClientScreenResponse, ClientScreenDetail

router = APIRouter()


@router.get("/history", response_model=List[ClientScreenResponse])
def list_processed_screenshots(
    skip: int = 0,
    limit: int = 50,
    matched_only: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(ClientScreen).order_by(ClientScreen.id.desc())
    
    if matched_only is True:
        query = query.filter(ClientScreen.matched_template_id.isnot(None))
    elif matched_only is False:
        query = query.filter(ClientScreen.matched_template_id.is_(None))
    
    results = query.offset(skip).limit(limit).all()
    return results


@router.get("/stats/summary")
def get_processing_stats(db: Session = Depends(get_db)):
    total = db.query(ClientScreen).count()
    matched = db.query(ClientScreen).filter(ClientScreen.matched_template_id.isnot(None)).count()
    unmatched = total - matched
    
    avg_result = db.query(func.avg(ClientScreen.similarity_score)).filter(
        ClientScreen.similarity_score.isnot(None),
        ClientScreen.similarity_score > 0
    ).scalar()
    
    avg = float(avg_result) if avg_result else 0
    
    return {
        "total_processed": total,
        "matched": matched,
        "unmatched": unmatched,
        "match_rate": f"{(matched/total*100):.1f}%" if total > 0 else "0%",
        "average_similarity_score": round(avg, 3)
    }


@router.get("/history/{screen_id}", response_model=ClientScreenDetail)
def get_processed_screenshot(screen_id: int, db: Session = Depends(get_db)):
    screen = db.query(ClientScreen).filter(ClientScreen.id == screen_id).first()
    if not screen:
        raise HTTPException(status_code=404, detail="Screenshot not found")
    return screen


@router.delete("/history/{screen_id}")
def delete_processed_screenshot(screen_id: int, db: Session = Depends(get_db)):
    screen = db.query(ClientScreen).filter(ClientScreen.id == screen_id).first()
    if not screen:
        raise HTTPException(status_code=404, detail="Screenshot not found")
    
    db.delete(screen)
    db.commit()
    return {"message": f"Screenshot {screen_id} deleted successfully"}
