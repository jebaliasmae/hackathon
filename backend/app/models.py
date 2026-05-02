from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    salary = Column(Float, nullable=False)
    marketing_consent = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    goals = relationship("Goal", back_populates="user")
    fixed_expenses = relationship("FixedExpense", back_populates="user")
    transactions = relationship("Transaction", back_populates="user")
    budget_plan = relationship("BudgetPlan", back_populates="user", uselist=False)
    profile = relationship("AnalyticsUserProfile", back_populates="user", uselist=False)


class Goal(Base):
    __tablename__ = "goals"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String, nullable=False)
    target_amount = Column(Float, nullable=False)
    duration_months = Column(Integer, nullable=False)
    current_savings = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="goals")


class FixedExpense(Base):
    __tablename__ = "fixed_expenses"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    category = Column(String, nullable=False)

    user = relationship("User", back_populates="fixed_expenses")


class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    amount = Column(Float, nullable=False)
    category = Column(String, nullable=False)
    description = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="transactions")


class BudgetPlan(Base):
    __tablename__ = "budget_plan"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    month = Column(String, nullable=False)  # e.g. "2025-06"
    total_budget = Column(Float, nullable=False)
    savings_target = Column(Float, nullable=False)
    allocations = Column(JSON, nullable=False)  # {category: amount}
    spent = Column(JSON, default={})  # {category: amount_spent}
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    user = relationship("User", back_populates="budget_plan")


class AnalyticsUserProfile(Base):
    __tablename__ = "analytics_user_profile"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    profile_type = Column(String)  # foodie, shopper, saver, etc.
    top_brands = Column(JSON, default=[])
    top_categories = Column(JSON, default=[])
    behavioral_tags = Column(JSON, default=[])
    insights_text = Column(JSON, default=[])  # list of human-readable insights
    anonymized = Column(Boolean, default=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    user = relationship("User", back_populates="profile")
