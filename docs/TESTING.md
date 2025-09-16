# Testing Guide

This document explains how to test the backend endpoints and the frontend flows.

## Backend API tests (manual)

Health:
```
curl http://127.0.0.1:8000/api/
curl http://127.0.0.1:8000/api/health
```

Create/update a profile:
```
curl -X POST http://127.0.0.1:8000/api/profile \
  -H 'Content-Type: application/json' \
  -d '{"name":"Maria Rodriguez","age":45,"gastritis_severity":"moderate","food_allergies":["shellfish","nuts"],"dietary_restrictions":["gluten-free"],"preferred_foods":["rice","chicken","bananas","oatmeal"],"disliked_foods":["spicy food","citrus fruits","tomatoes"]}'
```

Get a meal recommendation (fallback if AI is unavailable):
```
curl -X POST http://127.0.0.1:8000/api/recommendations/breakfast \
  -H 'Content-Type: application/json' \
  -d '{"meal_type":"breakfast","preferences":null}' | jq .
```

Other endpoints:
- GET /api/recommendations/history
- POST /api/food-tracking
- GET /api/food-tracking
- POST /api/symptoms
- GET /api/symptoms
- POST /api/shopping-lists
- GET /api/shopping-lists
- POST /api/shopping-lists/generate
- GET /api/education

## Frontend testing

Web (Expo):
- Open http://localhost:5173
- Confirm the header and greeting.
- Tap the meal cards to show an Alert with details and update Today’s Meals.

Native:
- Start with `npx expo@latest start` and press i/a.

## Automated test runner (optional)
- See backend_test.py for an end-to-end API testing script pointing to the Emergent preview URL. You can update BACKEND_URL to http://127.0.0.1:8000/api to run against local.
