from typing import List, Dict
from collections import defaultdict


def aggregate_by_category(transactions: list) -> Dict[str, float]:
    totals = defaultdict(float)
    for t in transactions:
        totals[t.category] += t.amount
    return dict(totals)


def detect_over_budget(
    category_totals: Dict[str, float],
    allocations: Dict[str, float],
) -> List[str]:
    over = []
    for cat, spent in category_totals.items():
        if spent > allocations.get(cat, 0):
            over.append(cat)
    return over


def detect_patterns(transactions: list) -> List[str]:
    patterns = []
    desc_counts = defaultdict(int)
    cat_counts = defaultdict(int)

    for t in transactions:
        desc_lower = t.description.lower()
        desc_counts[desc_lower] += 1
        cat_counts[t.category] += 1

    # Frequent descriptions
    for desc, count in desc_counts.items():
        if count >= 3:
            patterns.append(f"Vous avez dépensé chez '{desc}' {count} fois ce mois")

    # Dominant category
    if cat_counts:
        top_cat = max(cat_counts, key=cat_counts.get)
        patterns.append(f"Votre catégorie la plus fréquente est '{top_cat}' ({cat_counts[top_cat]} transactions)")

    return patterns


def generate_recommendations(
    over_budget_categories: List[str],
    category_totals: Dict[str, float],
    allocations: Dict[str, float],
) -> List[str]:
    recs = []
    for cat in over_budget_categories:
        over_amount = category_totals.get(cat, 0) - allocations.get(cat, 0)
        recs.append(
            f"Réduisez votre budget '{cat}' de {over_amount:.0f} € pour rester dans les limites"
        )
    if not recs:
        recs.append("Excellent ! Vous respectez tous vos budgets ce mois-ci.")
    return recs
