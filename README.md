# SpendMind 💰

> Intelligent budget management — Hackathon build

## Project Structure

```
spendmind/
├── backend/
│   ├── main.py                          # FastAPI app
│   ├── init_db.py                       # DB table creation script
│   ├── requirements.txt
│   ├── Dockerfile
│   └── app/
│       ├── database.py                  # SQLAlchemy engine + session
│       ├── models.py                    # All DB models
│       ├── schemas.py                   # Pydantic schemas
│       ├── routers/
│       │   ├── users.py                 # POST /api/users/onboarding
│       │   ├── budget.py                # GET/POST /api/budget/{id}
│       │   ├── transactions.py          # GET/POST /api/transactions/{id}
│       │   ├── insights.py              # GET /api/insights/{id}
│       │   └── dashboard.py             # GET /api/dashboard/{id}
│       └── services/
│           ├── budget_engine.py         # Budget generation & recalculation
│           ├── insights_engine.py       # Pattern detection & recommendations
│           ├── recommendation_engine.py # Behavioral profile builder
│           └── llm_engine.py            # Claude API integration
├── docker-compose.yml
└── spendmind-app.html                   # Standalone frontend demo
```

## Database Schema

```
users            → id, name, email, salary, marketing_consent
goals            → id, user_id, name, target_amount, duration_months, current_savings
fixed_expenses   → id, user_id, name, amount, category
transactions     → id, user_id, amount, category, description, created_at
budget_plan      → id, user_id, month, total_budget, savings_target, allocations (JSON), spent (JSON)
analytics_user_profile → id, user_id, profile_type, top_brands, top_categories, behavioral_tags, insights_text
```

## REST API

| Method | Endpoint                          | Description                  |
|--------|-----------------------------------|------------------------------|
| POST   | /api/users/onboarding             | Onboard user + generate plan |
| GET    | /api/dashboard/{user_id}          | Full dashboard data          |
| POST   | /api/transactions/{user_id}       | Add transaction + recalc     |
| GET    | /api/transactions/{user_id}       | List all transactions        |
| GET    | /api/budget/{user_id}             | Get budget plan              |
| POST   | /api/budget/{user_id}/recalculate | Force recalculation          |
| GET    | /api/insights/{user_id}           | Get insights + patterns      |
| GET    | /api/insights/{user_id}/profile   | Get behavioral profile       |

## Quick Start

### Option 1 — Docker (recommended)
```bash
docker-compose up --build
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
```

### Option 2 — Local
```bash
cd backend
pip install -r requirements.txt
# Set DATABASE_URL in .env
python init_db.py
uvicorn main:app --reload
```

### Frontend Demo
Open `spendmind-app.html` directly in browser — fully functional with mock data engine.

## Budget Algorithm

```
spendable = salary - fixed_expenses - monthly_savings_target

allocations = {
  alimentation: spendable × 0.35
  transport:    spendable × 0.15
  shopping:     spendable × 0.20
  loisirs:      spendable × 0.15
  autres:       spendable × 0.15
}

On each transaction:
  1. Update spent[category] += amount
  2. If spent[category] > allocations[category]:
       overage = spent - allocated
       redistribute overage proportionally from other categories
```

## Behavioral Profile Engine

Analyzes transaction descriptions to:
- Extract brand/restaurant mentions (Zara, McDonald's, Carrefour…)
- Count frequency of visits per brand
- Classify user as: `foodie | shopper | saver | lifestyle | balanced`
- Generate human-readable behavioral insights

## LLM Integration (Claude)

Set `ANTHROPIC_API_KEY` env variable.
The system builds a contextual prompt with profile + budget + insights
and calls `claude-3-haiku` for 3 personalized recommendations.
Falls back to rule-based engine if key is missing.
