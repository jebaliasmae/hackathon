from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.services.budget_engine import recalculate_budget

router = APIRouter()


@router.get("/{user_id}", response_model=schemas.BudgetPlanOut)
def get_budget(user_id: int, db: Session = Depends(get_db)):
    plan = db.query(models.BudgetPlan).filter(models.BudgetPlan.user_id == user_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Budget plan not found")
    return plan


@router.post("/{user_id}/recalculate", response_model=schemas.BudgetPlanOut)
def recalculate(user_id: int, db: Session = Depends(get_db)):
    plan = db.query(models.BudgetPlan).filter(models.BudgetPlan.user_id == user_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Budget plan not found")
    new_alloc = recalculate_budget(plan.allocations, plan.spent or {})
    plan.allocations = new_alloc
    db.commit()
    db.refresh(plan)
    return plan
