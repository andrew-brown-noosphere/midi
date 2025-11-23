#!/bin/bash

echo "🔧 Installing missing dependencies for Groove Controls..."

# Make sure we're in the right directory
if [ ! -f "package.json" ]; then
    echo "❌ Error: package.json not found. Make sure you're in the midi-ui directory."
    exit 1
fi

echo "📦 Installing lucide-react..."
npm install lucide-react

echo "📦 Installing Tailwind CSS..."
npm install -D tailwindcss postcss autoprefixer

echo "✅ Dependencies installed!"
echo ""
echo "🚀 Now restart your dev server:"
echo "npm run dev"
echo ""
echo "Then open http://localhost:5173 and you should see the new Groove Controls!"
