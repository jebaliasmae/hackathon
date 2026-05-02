from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.services.budget_engine import generate_budget_plan, get_current_month

router = APIRouter()


@router.post("/onboarding", response_model=schemas.UserOut)
def onboard_user(data: schemas.OnboardingRequest, db: Session = Depends(get_db)):
    # Check duplicate
    existing = db.query(models.User).filter(models.User.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = models.User(
        name=data.name,
        email=data.email,
        salary=data.salary,
        marketing_consent=data.marketing_consent,
    )
    db.add(user)
    db.flush()

    # Fixed expenses
    fixed_total = 0.0
    for fe in data.fixed_expenses:
        exp = models.FixedExpense(
            user_id=user.id,
            name=fe.name,
            amount=fe.amount,
            category=fe.category,
        )
        db.add(exp)
        fixed_total += fe.amount

    # Goal
    monthly_savings = data.goal.target_amount / data.goal.duration_months
    goal = models.Goal(
        user_id=user.id,
        name=data.goal.name,
        target_amount=data.goal.target_amount,
        duration_months=data.goal.duration_months,
    )
    db.add(goal)
    db.flush()

    # Generate budget plan
    allocations, actual_savings = generate_budget_plan(data.salary, fixed_total, monthly_savings)
    plan = models.BudgetPlan(
        user_id=user.id,
        month=get_current_month(),
        total_budget=data.salary - fixed_total,
        savings_target=actual_savings,
        allocations=allocations,
        spent={},
    )
    db.add(plan)

    # Empty profile
    profile = models.AnalyticsUserProfile(user_id=user.id)
    db.add(profile)

    db.commit()
    db.refresh(user)
    return user
