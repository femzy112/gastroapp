# Backend Guide

This document covers the backend (FastAPI + MongoDB) for GastroApp.

## Run locally
```
python3 -m venv backend/.venv
source backend/.venv/bin/activate
pip install --upgrade pip
pip install fastapi==0.110.1 uvicorn==0.25.0 python-dotenv==1.1.1 motor==3.3.1 pydantic==2.11.7 starlette==0.37.2 pymongo==4.5.0
MONGO_URL="mongodb://localhost:27017" DB_NAME="test_database" uvicorn backend.server:app --host 127.0.0.1 --port 8000
```

Health endpoints:
```
curl http://127.0.0.1:8000/api/
curl http://127.0.0.1:8000/api/health
```

## API overview
- POST /api/profile — create/update profile for default_user
- GET /api/profile — fetch profile
- POST /api/recommendations/{meal_type} — get a meal recommendation
- GET /api/recommendations/history — last 50 recommendations
- POST /api/food-tracking — log a meal
- GET /api/food-tracking — list logs
- POST /api/symptoms — log symptoms
- GET /api/symptoms — list symptoms
- POST /api/shopping-lists — create list
- GET /api/shopping-lists — list lists
- POST /api/shopping-lists/generate — generate list from recent meals
- GET /api/education — static educational content

OpenAPI: http://127.0.0.1:8000/openapi.json

## AI integration
- The function get_ai_meal_recommendation() uses emergentintegrations.llm.chat if available.
- If EMERGENT_LLM_KEY is not set or the package is missing, it falls back to built-in recommendations.

To enable AI:
- Install the private emergentintegrations package.
- Set EMERGENT_LLM_KEY in backend/.env.
