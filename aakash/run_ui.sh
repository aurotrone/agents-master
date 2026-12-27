#!/bin/bash

pid=$(lsof -t -i :8080)
if [ -n "$pid" ]; then
  kill "$pid"
fi

cd aakash-frontend || exit 1

if [ ! -f .env ]; then
  cp .env.example .env
  echo "[ERROR] Set AAKASH_API_KEY in aakash-frontend/.env."
fi

npm install --silent
npm run start
