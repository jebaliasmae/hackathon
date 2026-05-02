from typing import List, Dict
from datetime import datetime

CATEGORIES = ["alimentation", "transport", "shopping", "loisirs", "autres"]

# Default allocation weights (sum = 1.0)
DEFAULT_WEIGHTS = {
    "alimentation": 0.35,
    "transport": 0.15,
    "shopping": 0.20,
    "loisirs": 0.15,
    "autres": 0.15,
}


def generate_budget_plan(
    salary: float,
    fixed_expenses_total: float,
    savings_target: float,
) -> Dict[str, float]:
    """
    Generate initial budget allocations.
    spendable = salary - fixed_expenses - savings_target
    """
    spendable = salary - fixed_expenses_total - savings_target
    if spendable < 0:
        # Cannot meet savings goal, reduce savings proportionally
        spendable = salary - fixed_expenses_total
        savings_target = 0.0

    allocations = {cat: round(spendable * weight, 2) for cat, weight in DEFAULT_WEIGHTS.items()}
    return allocations, savings_target


def recalculate_budget(
    allocations: Dict[str, float],
    spent: Dict[str, float],
) -> Dict[str, float]:
    """
    After each transaction, check for overages and redistribute.
    Overage in one category is taken proportionally from others.
    """
    new_allocations = dict(allocations)

    for cat in CATEGORIES:
        s = spent.get(cat, 0)
        a = allocations.get(cat, 0)
        if s > a:
            overage = s - a
            new_allocations[cat] = s  # Accept the overage
            # Redistribute from other categories proportionally
            other_cats = [c for c in CATEGORIES if c != cat and new_allocations.get(c, 0) > 0]
            total_other = sum(new_allocations.get(c, 0) for c in other_cats)
            if total_other > 0:
                for oc in other_cats:
                    ratio = new_allocations[oc] / total_other
                    reduction = min(overage * ratio, new_allocations[oc])
                    new_allocations[oc] = round(new_allocations[oc] - reduction, 2)

    return new_allocations


def compute_savings_progress(
    salary: float,
    fixed_total: float,
    total_spent: float,
    savings_target: float,
) -> float:
    """Return actual savings this month as a float."""
    return max(0.0, salary - fixed_total - total_spent)


def get_current_month() -> str:
    return datetime.now().strftime("%Y-%m")
