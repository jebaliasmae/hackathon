"""
SpendMind — LLM Recommendation Engine
Mock + real Anthropic API integration
"""

import json
import httpx
import os

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")


def build_llm_prompt(user_profile: dict, budget: dict, insights: dict) -> str:
    return f"""
Tu es un conseiller financier bienveillant et pragmatique pour l'application SpendMind.

Voici le profil de l'utilisateur :
- Type de profil : {user_profile.get('profile_type', 'inconnu')}
- Catégories préférées : {', '.join(user_profile.get('top_categories', []))}
- Marques fréquentes : {', '.join(user_profile.get('top_brands', []))}
- Tags comportementaux : {', '.join(user_profile.get('behavioral_tags', []))}

Budget ce mois :
- Épargne cible : {budget.get('savings_target', 0)} €
- Allocations : {json.dumps(budget.get('allocations', {}), ensure_ascii=False)}
- Dépensé : {json.dumps(budget.get('spent', {}), ensure_ascii=False)}

Catégories en dépassement : {', '.join(insights.get('over_budget_categories', [])) or 'Aucune'}
Patterns détectés : {'; '.join(insights.get('patterns', [])) or 'Aucun'}

Génère exactement 3 recommandations personnalisées, courtes (1-2 phrases chacune), 
pratiques et bienveillantes. Commence chaque recommandation par un emoji pertinent.
Réponds en JSON avec le format : {{"recommendations": ["...", "...", "..."]}}
"""


async def get_llm_recommendations(user_profile: dict, budget: dict, insights: dict) -> list[str]:
    """
    Call Anthropic Claude API for personalized recommendations.
    Falls back to rule-based if API key missing.
    """
    if not ANTHROPIC_API_KEY:
        return _fallback_recommendations(insights)

    prompt = build_llm_prompt(user_profile, budget, insights)

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": ANTHROPIC_API_KEY,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": "claude-3-haiku-20240307",
                "max_tokens": 400,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=15.0,
        )

    if response.status_code != 200:
        return _fallback_recommendations(insights)

    content = response.json()["content"][0]["text"]
    try:
        data = json.loads(content)
        return data.get("recommendations", _fallback_recommendations(insights))
    except json.JSONDecodeError:
        return _fallback_recommendations(insights)


def _fallback_recommendations(insights: dict) -> list[str]:
    """Rule-based fallback."""
    recs = []
    over = insights.get("over_budget_categories", [])
    totals = insights.get("category_totals", {})
    allocs = {}  # Would need budget passed in for real comparison

    if not over:
        recs.append("🎉 Félicitations ! Vous respectez tous vos budgets ce mois-ci.")
        recs.append("💰 Continuez sur cette lancée — chaque euro économisé rapproche de votre objectif.")
    else:
        for cat in over[:2]:
            recs.append(f"⚠️ Votre budget '{cat}' est dépassé — essayez de limiter vos dépenses dans cette catégorie.")

    recs.append("📊 Analysez vos descriptions de transactions pour repérer vos dépenses impulsives.")
    return recs[:3]
