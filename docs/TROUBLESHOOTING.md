# Troubleshooting

This page lists common issues and fixes when running GastroApp locally.

## Backend

Problem: ImportError: cannot import name '_QUERY_OPTIONS' from 'pymongo.cursor'
- Cause: motor version expects a compatible pymongo version.
- Fix: use motor==3.3.1 with pymongo==4.5.0 (as in Quickstart).

Problem: AI recommendation error: No module named 'emergentintegrations'
- Cause: private package not installed.
- Fix: backend falls back automatically to built-in meals. To enable AI, install the private package and set EMERGENT_LLM_KEY in backend/.env.

Problem: MongoDB connection refused
- Ensure MongoDB is running:
```
brew services start mongodb-community@7.0
```
- Verify port:
```
lsof -iTCP:27017 -sTCP:LISTEN
```

## Frontend

Problem: Alert content not visible in browser
- On web, native Alert is not ideal for rich content. Consider switching to a modal or a bottom sheet to display recommendation details.

Problem: Expo CLI missing
- Use npx:
```
cd frontend
npx expo@latest --version
```

Problem: Wrong backend URL
- Ensure frontend/.env contains:
```
EXPO_PUBLIC_BACKEND_URL=http://127.0.0.1:8000
```
