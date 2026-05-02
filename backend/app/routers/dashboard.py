from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas

router = APIRouter()


@router.get("/{user_id}", response_model=schemas.DashboardOut)
def get_dashboard(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    plan = db.query(models.BudgetPlan).filter(models.BudgetPlan.user_id == user_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Budget plan not found")

    goal = db.query(models.Goal).filter(models.Goal.user_id == user_id).first()
    transactions = (
        db.query(models.Transaction)
        .filter(models.Transaction.user_id == user_id)
        .order_by(models.Transaction.created_at.desc())
        .limit(5)
        .all()
    )

    spent = plan.spent or {}
    total_spent = sum(spent.values())
    remaining = max(0.0, plan.total_budget - plan.savings_target - total_spent)

    # Goal progress
    fixed_total = sum(
        fe.amount for fe in db.query(models.FixedExpense).filter(
            models.FixedExpense.user_id == user_id
        ).all()
    )
    actual_savings = max(0.0, user.salary - fixed_total - total_spent)
    goal_progress = 0.0
    if goal:
        monthly_target = goal.target_amount / goal.duration_months
        goal_progress = min(100.0, (actual_savings / monthly_target) * 100) if monthly_target > 0 else 0

    top_cat = max(spent, key=spent.get) if spent else "N/A"

    return {
        "user": user,
        "budget": plan,
        "goal_progress": round(goal_progress, 1),
        "remaining_budget": round(remaining, 2),
        "top_spending_category": top_cat,
        "recent_transactions": transactions,
    }
