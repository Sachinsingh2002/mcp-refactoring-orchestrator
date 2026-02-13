#!/bin/bash

# Setup script for AI-Powered Codebase Refactoring Orchestrator

echo "🚀 Setting up AI-Powered Codebase Refactoring Orchestrator..."
echo ""

# Check Python version
echo "📋 Checking Python version..."
python3 --version || { echo "❌ Python 3 not found. Please install Python 3.9+"; exit 1; }

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv || { echo "❌ Failed to create virtual environment"; exit 1; }

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate || { echo "❌ Failed to activate virtual environment"; exit 1; }

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt || { echo "❌ Failed to install dependencies"; exit 1; }

# Create directories
echo "📁 Creating directories..."
mkdir -p workspace
mkdir -p output
mkdir -p logs
mkdir -p tests

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "⚙️  Creating .env file..."
    if [ -f .env.example ]; then
        cp .env.example .env
        echo "✅ Created .env file. Please edit it with your API keys."
    else
        echo "⚠️  .env.example not found. Creating basic .env file..."
        cat > .env << EOF
# GitHub Configuration
GITHUB_TOKEN=
GITHUB_REPO=

# LLM Configuration
OPENAI_API_KEY=
ANTHROPIC_API_KEY=

# Default LLM Provider
LLM_PROVIDER=openai
LLM_MODEL=gpt-3.5-turbo

# Archestra Configuration
ARCHESTRA_URL=http://localhost:3000

# Security Settings
REQUIRE_APPROVAL=true

# File Paths
WORKSPACE_DIR=./workspace
OUTPUT_DIR=./output
LOG_DIR=./logs
EOF
        echo "✅ Created .env file. Please add your API keys."
    fi
else
    echo "✅ .env file already exists"
fi

# Initialize git in workspace if not already
if [ ! -d workspace/.git ]; then
    echo "🔧 Initializing git in workspace..."
    cd workspace && git init && cd ..
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "📝 Next steps:"
echo "1. Edit .env file with your API keys"
echo "2. Activate virtual environment: source venv/bin/activate"
echo "3. Run demo: python main.py --codebase-path demo_project --no-approval"
echo ""
echo "📚 See SETUP.md for detailed instructions"

