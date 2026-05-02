from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.services.insights_engine import (
    aggregate_by_category, detect_over_budget,
    detect_patterns, generate_recommendations
)

router = APIRouter()


@router.get("/{user_id}", response_model=schemas.InsightOut)
def get_insights(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    plan = db.query(models.BudgetPlan).filter(models.BudgetPlan.user_id == user_id).first()
    transactions = db.query(models.Transaction).filter(
        models.Transaction.user_id == user_id
    ).all()

    category_totals = aggregate_by_category(transactions)
    allocations = plan.allocations if plan else {}
    over_budget = detect_over_budget(category_totals, allocations)
    patterns = detect_patterns(transactions)
    recommendations = generate_recommendations(over_budget, category_totals, allocations)

    return {
        "category_totals": category_totals,
        "over_budget_categories": over_budget,
        "patterns": patterns,
        "recommendations": recommendations,
    }


@router.get("/{user_id}/profile", response_model=schemas.ProfileOut)
def get_profile(user_id: int, db: Session = Depends(get_db)):
    profile = db.query(models.AnalyticsUserProfile).filter(
        models.AnalyticsUserProfile.user_id == user_id
    ).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile
