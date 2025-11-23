#!/bin/bash
# Install required dependencies for groove controls

echo "Installing lucide-react and tailwindcss..."
npm install lucide-react
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p

echo "Dependencies installed! Now run:"
echo "1. npm run dev"
echo "2. Open http://localhost:5173"
