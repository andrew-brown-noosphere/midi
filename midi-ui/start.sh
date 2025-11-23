#!/bin/bash

# Experimental Music System - Complete Startup Script

echo "🎵 Starting Experimental Music System..."
echo "======================================="

# Check if we're in the right directory
if [ ! -f "package.json" ]; then
    echo "❌ Error: Please run this script from the midi-ui root directory"
    exit 1
fi

# Install frontend dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "📦 Installing frontend dependencies..."
    npm install lucide-react
    npm install -D tailwindcss postcss autoprefixer
fi

# Install backend dependencies if needed
if [ ! -d "backend/venv" ]; then
    echo "🐍 Setting up Python virtual environment..."
    cd backend
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    cd ..
else
    echo "✅ Python environment already exists"
fi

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

echo ""
echo "🚀 Starting backend server..."
cd backend
source venv/bin/activate
python main.py &
BACKEND_PID=$!
cd ..

# Wait a moment for backend to start
sleep 3

echo "🎛️ Starting frontend development server..."
npm run dev &
FRONTEND_PID=$!

echo ""
echo "✅ System is starting up!"
echo ""
echo "🎛️ Frontend: http://localhost:5173"
echo "🔌 Backend API: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
echo "🎵 Ready for experimental music creation!"
echo "Press Ctrl+C to stop both servers"
echo ""

# Wait for user to stop
wait
