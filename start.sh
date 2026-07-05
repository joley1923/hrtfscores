#!/bin/bash

# AutoContent Studio Start Script

echo "🚀 Starting AutoContent Studio..."
echo "================================"

# Create directories if they don't exist
mkdir -p assets/audio assets/media assets/videos config

# Check if API keys exist
if [ ! -f "config/api_keys.json" ]; then
    echo "⚠️  API keys file not found! Creating default..."
    cat > config/api_keys.json << 'EOF'
{
  "elevenlabs": "",
  "shotstack": {
    "production": "",
    "sandbox": ""
  },
  "google_ai_studio": ""
}
EOF
    echo "✅ Created config/api_keys.json. Please add your API keys!"
fi

# Install dependencies if needed
echo "📦 Checking dependencies..."
python3 -c "import fastapi; import streamlit" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📦 Installing dependencies..."
    python3 -m pip install -q fastapi uvicorn requests pydantic beautifulsoup4 lxml streamlit
fi

# Start backend in background
echo "🏗️  Starting backend server..."
cd app/backend
python3 main.py &
BACKEND_PID=$!
cd ../..

# Wait for backend to start
sleep 3

# Check if backend is running
curl -s http://localhost:8000/ > /dev/null
if [ $? -ne 0 ]; then
    echo "❌ Backend failed to start. Check errors above."
    kill $BACKEND_PID
    exit 1
fi

echo "✅ Backend running at http://localhost:8000"

# Start frontend
echo "🎨 Starting frontend..."
cd app/frontend
streamlit run app.py --server.port=8501 --server.address=0.0.0.0

# Cleanup on exit
kill $BACKEND_PID
