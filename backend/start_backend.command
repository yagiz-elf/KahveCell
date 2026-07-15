#!/bin/bash

# Bu dosya macOS'ta backend'i tek komutla başlatır.
cd "$(dirname "$0")" || exit 1

echo "KahveCell backend başlatılıyor..."
echo "Tarayıcında şu adresi aç: http://127.0.0.1:8000"
echo "Durdurmak için bu pencerede Control + C tuşlarına bas."
echo ""

./.venv/bin/python -m uvicorn app.main:app --reload --reload-dir app --host 127.0.0.1 --port 8000
