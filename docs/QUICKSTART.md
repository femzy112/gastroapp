# Quickstart

This is the fastest way to run GastroApp locally and see meal recommendations working end-to-end.

Prerequisites
- macOS with Homebrew
- Node.js (v18+). Node 24 works fine.
- Python 3.11+

Steps
1) Install and start MongoDB
```
brew tap mongodb/brew
brew install mongodb-community@7.0
brew services start mongodb-community@7.0
```

2) Start the backend (FastAPI)
```
python3 -m venv backend/.venv
source backend/.venv/bin/activate
pip install --upgrade pip
# install only the minimal deps for local dev
pip install fastapi==0.110.1 uvicorn==0.25.0 python-dotenv==1.1.1 motor==3.3.1 pydantic==2.11.7 starlette==0.37.2 pymongo==4.5.0
# run the API
MONGO_URL="mongodb://localhost:27017" DB_NAME="test_database" uvicorn backend.server:app --host 127.0.0.1 --port 8000
```
Verify:
```
curl http://127.0.0.1:8000/api/
curl http://127.0.0.1:8000/api/health
```

3) Seed a default user (optional but recommended)
```
curl -X POST http://127.0.0.1:8000/api/profile \
  -H 'Content-Type: application/json' \
  -d '{"name":"Maria Rodriguez","age":45,"gastritis_severity":"moderate","food_allergies":["shellfish","nuts"],"dietary_restrictions":["gluten-free"],"preferred_foods":["rice","chicken","bananas","oatmeal"],"disliked_foods":["spicy food","citrus fruits","tomatoes"]}'
```

4) Start the frontend (Expo web)
```
cd frontend
# local backend URL
echo 'EXPO_PUBLIC_BACKEND_URL=http://127.0.0.1:8000' > .env
yarn install
npx expo@latest start --web --port 5173
```
Open: http://localhost:5173

5) Test the flow
- You should see Gastitis Diet Helper and Hello, Maria Rodriguez!
- Tap Breakfast/Lunch/Dinner/Snack to generate a recommendation alert and update Today’s Meals.

Notes
- AI fallback: If the emergentintegrations package is not available, the backend will return built-in gastritis-friendly meals with complete recipes. To enable AI suggestions, install the private package and set EMERGENT_LLM_KEY in backend/.env.
