from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict
from datetime import datetime


class FixedExpenseIn(BaseModel):
    name: str
    amount: float
    category: str


class GoalIn(BaseModel):
    name: str
    target_amount: float
    duration_months: int


class OnboardingRequest(BaseModel):
    name: str
    email: EmailStr
    salary: float
    marketing_consent: bool = False
    fixed_expenses: List[FixedExpenseIn] = []
    goal: GoalIn


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    salary: float
    marketing_consent: bool

    class Config:
        from_attributes = True


class TransactionIn(BaseModel):
    amount: float
    category: str
    description: str


class TransactionOut(BaseModel):
    id: int
    amount: float
    category: str
    description: str
    created_at: datetime

    class Config:
        from_attributes = True


class BudgetPlanOut(BaseModel):
    id: int
    month: str
    total_budget: float
    savings_target: float
    allocations: Dict[str, float]
    spent: Dict[str, float]

    class Config:
        from_attributes = True


class DashboardOut(BaseModel):
    user: UserOut
    budget: BudgetPlanOut
    goal_progress: float  # percentage
    remaining_budget: float
    top_spending_category: str
    recent_transactions: List[TransactionOut]


class InsightOut(BaseModel):
    category_totals: Dict[str, float]
    over_budget_categories: List[str]
    patterns: List[str]
    recommendations: List[str]


class ProfileOut(BaseModel):
    profile_type: str
    top_brands: List[str]
    top_categories: List[str]
    behavioral_tags: List[str]
    insights_text: List[str]
