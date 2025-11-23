#!/bin/bash

echo "🎵 Starting Experimental Music System (Frontend Corrected)..."
echo "============================================================"

# Check if we're in the right directory
if [ ! -f "frontend/package.json" ]; then
    echo "❌ Error: Please run this script from the midi-ui root directory"
    exit 1
fi

# Backend setup
echo "🐍 Setting up backend..."
cd backend
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi
source venv/bin/activate
pip install -r requirements.txt

# Start backend in background
echo "🚀 Starting backend server..."
python main.py &
BACKEND_PID=$!
cd ..

# Frontend setup  
echo "🎛️ Setting up frontend..."
cd frontend

# The frontend already has all dependencies, just start it
echo "🚀 Starting frontend development server..."
npm run dev &
FRONTEND_PID=$!
cd ..

# Function to kill background processes on exit
cleanup() {
    echo "🛑 Shutting down..."
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
    fi
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Wait a moment for servers to start
sleep 3

echo ""
echo "✅ System is starting up!"
echo ""
echo "🎛️ Frontend: http://localhost:5173"
echo "🔌 Backend API: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
echo "🎵 The Groove Controls should now be visible!"
echo "Press Ctrl+C to stop both servers"
echo ""

# Wait for user to stop
wait
