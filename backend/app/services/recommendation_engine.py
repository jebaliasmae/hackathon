from typing import List, Dict
from collections import Counter
import re

# Known brand keywords for detection
BRAND_KEYWORDS = [
    "zara", "h&m", "mango", "primark", "sephora", "fnac", "ikea", "decathlon",
    "carrefour", "leclerc", "monoprix", "auchan", "lidl", "aldi",
    "mcdonald", "mcdo", "burger king", "kfc", "pizza hut", "domino",
    "starbucks", "café", "netflix", "spotify", "amazon", "uber", "bolt",
    "glovo", "deliveroo", "sushi", "pizza", "restaurant", "boulangerie",
]

FOODIE_KEYWORDS = ["restaurant", "café", "pizza", "sushi", "burger", "mcdo", "kfc",
                   "starbucks", "boulangerie", "deliveroo", "glovo", "uber eats"]
SHOPPER_KEYWORDS = ["zara", "h&m", "mango", "primark", "sephora", "shopping", "vêtement"]
SAVER_THRESHOLD = 0.2  # If savings > 20% of salary, tag as saver


def extract_brands(descriptions: List[str]) -> Counter:
    brand_counter = Counter()
    for desc in descriptions:
        desc_lower = desc.lower()
        for brand in BRAND_KEYWORDS:
            if brand in desc_lower:
                brand_counter[brand] += 1
    return brand_counter


def determine_profile_type(
    descriptions: List[str],
    category_totals: Dict[str, float],
    salary: float,
    total_savings: float,
) -> str:
    desc_text = " ".join(descriptions).lower()

    foodie_score = sum(1 for kw in FOODIE_KEYWORDS if kw in desc_text)
    shopper_score = sum(1 for kw in SHOPPER_KEYWORDS if kw in desc_text)
    loisirs = category_totals.get("loisirs", 0)
    alimentation = category_totals.get("alimentation", 0)

    if total_savings / max(salary, 1) >= SAVER_THRESHOLD:
        return "saver"
    if foodie_score >= 3 or alimentation > category_totals.get("shopping", 0) * 1.5:
        return "foodie"
    if shopper_score >= 2 or category_totals.get("shopping", 0) > alimentation:
        return "shopper"
    if loisirs > alimentation:
        return "lifestyle"
    return "balanced"


def build_behavioral_insights(
    descriptions: List[str],
    category_totals: Dict[str, float],
    transactions: list,
) -> List[str]:
    insights = []
    brand_counter = extract_brands(descriptions)

    if brand_counter:
        top = brand_counter.most_common(3)
        for brand, count in top:
            insights.append(f"Cet utilisateur dépense régulièrement chez '{brand.capitalize()}' ({count}x)")

    # Restaurant frequency
    resto_count = sum(1 for t in transactions if any(
        kw in t.description.lower() for kw in FOODIE_KEYWORDS
    ))
    if resto_count >= 4:
        insights.append(f"Cet utilisateur va au restaurant ou commande {resto_count} fois par mois")

    # Top category
    if category_totals:
        top_cat = max(category_totals, key=category_totals.get)
        insights.append(f"Sa principale dépense est '{top_cat}' avec {category_totals[top_cat]:.0f} €")

    return insights


def generate_behavioral_tags(
    profile_type: str,
    brand_counter: Counter,
    category_totals: Dict[str, float],
) -> List[str]:
    tags = [f"Profil: {profile_type}"]
    top_cats = sorted(category_totals, key=category_totals.get, reverse=True)[:2]
    for cat in top_cats:
        tags.append(f"Gros budget {cat}")
    if brand_counter:
        tags.append(f"Fidèle à {brand_counter.most_common(1)[0][0].capitalize()}")
    return tags


def build_user_profile(
    transactions: list,
    salary: float,
    total_savings: float,
) -> dict:
    descriptions = [t.description for t in transactions]
    category_totals: Dict[str, float] = {}
    for t in transactions:
        category_totals[t.category] = category_totals.get(t.category, 0) + t.amount

    brand_counter = extract_brands(descriptions)
    top_brands = [b for b, _ in brand_counter.most_common(5)]
    top_categories = sorted(category_totals, key=category_totals.get, reverse=True)[:3]
    profile_type = determine_profile_type(descriptions, category_totals, salary, total_savings)
    insights_text = build_behavioral_insights(descriptions, category_totals, transactions)
    behavioral_tags = generate_behavioral_tags(profile_type, brand_counter, category_totals)

    return {
        "profile_type": profile_type,
        "top_brands": top_brands,
        "top_categories": top_categories,
        "behavioral_tags": behavioral_tags,
        "insights_text": insights_text,
    }
