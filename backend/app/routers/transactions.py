from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.services.budget_engine import recalculate_budget
from app.services.recommendation_engine import build_user_profile

router = APIRouter()


@router.post("/{user_id}", response_model=schemas.TransactionOut)
def add_transaction(user_id: int, data: schemas.TransactionIn, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    plan = db.query(models.BudgetPlan).filter(models.BudgetPlan.user_id == user_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Budget plan not found")

    # Add transaction
    transaction = models.Transaction(
        user_id=user_id,
        amount=data.amount,
        category=data.category,
        description=data.description,
    )
    db.add(transaction)
    db.flush()

    # Update spent
    spent = dict(plan.spent or {})
    spent[data.category] = spent.get(data.category, 0) + data.amount

    # Recalculate allocations
    new_allocations = recalculate_budget(plan.allocations, spent)
    plan.allocations = new_allocations
    plan.spent = spent

    # Update behavioral profile
    all_transactions = db.query(models.Transaction).filter(
        models.Transaction.user_id == user_id
    ).all()

    fixed_total = sum(
        fe.amount for fe in db.query(models.FixedExpense).filter(
            models.FixedExpense.user_id == user_id
        ).all()
    )
    total_spent = sum(t.amount for t in all_transactions)
    total_savings = max(0.0, user.salary - fixed_total - total_spent)

    profile_data = build_user_profile(all_transactions, user.salary, total_savings)
    profile = db.query(models.AnalyticsUserProfile).filter(
        models.AnalyticsUserProfile.user_id == user_id
    ).first()
    if profile:
        profile.profile_type = profile_data["profile_type"]
        profile.top_brands = profile_data["top_brands"]
        profile.top_categories = profile_data["top_categories"]
        profile.behavioral_tags = profile_data["behavioral_tags"]
        profile.insights_text = profile_data["insights_text"]

    db.commit()
    db.refresh(transaction)
    return transaction


@router.get("/{user_id}", response_model=list[schemas.TransactionOut])
def get_transactions(user_id: int, db: Session = Depends(get_db)):
    return db.query(models.Transaction).filter(
        models.Transaction.user_id == user_id
    ).order_by(models.Transaction.created_at.desc()).all()
