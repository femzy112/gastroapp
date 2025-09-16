# Frontend Guide

This document covers the frontend (Expo + React Native) for GastroApp.

## Run locally (web)
```
cd frontend
# set the backend URL for local dev
echo 'EXPO_PUBLIC_BACKEND_URL=http://127.0.0.1:8000' > .env
# install deps
yarn install
# start web
npx expo@latest start --web --port 5173
```
Open: http://localhost:5173

## Run on iOS/Android (optional)
```
cd frontend
npx expo@latest start
# then press i (iOS simulator) or a (Android emulator) if available
```

## Known UI tweaks
- The “Alert” shows recommendation details on native. On web, alert rendering may vary by browser; consider a modal for richer display.
- Dashboard stats typos fixed: symptomFreeDays is consistent.
