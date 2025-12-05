#!/bin/bash

# Deployment script for FIR Document Extraction System
# This script helps with Git operations and deployment preparation

echo "🚀 FIR Document Extraction System - Deployment Helper"
echo "====================================================="

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "📝 Initializing Git repository..."
    git init
    echo "✅ Git repository initialized"
else
    echo "✅ Git repository already initialized"
fi

# Check if .gitignore exists
if [ ! -f ".gitignore" ]; then
    echo "❌ .gitignore file not found!"
    exit 1
else
    echo "✅ .gitignore file found"
fi

# Add all files
echo "📦 Adding files to Git..."
git add .

# Check status
echo "📊 Git status:"
git status --short

# Prompt for commit message
echo ""
echo "💬 Enter commit message (or press Enter for default):"
read commit_message

if [ -z "$commit_message" ]; then
    commit_message="Initial commit: FIR Document Extraction System with Render deployment"
fi

# Commit changes
echo "💾 Committing changes..."
git commit -m "$commit_message"

echo "✅ Changes committed successfully"

# Check if remote origin exists
if git remote get-url origin > /dev/null 2>&1; then
    echo "✅ Remote origin already configured"
    echo "🌐 Current remote URL: $(git remote get-url origin)"
else
    echo "⚠️  No remote origin configured"
    echo "💡 To add a remote repository:"
    echo "   git remote add origin https://github.com/your-username/your-repo-name.git"
    echo "   git push -u origin main"
fi

echo ""
echo "🎉 Repository is ready for deployment!"
echo ""
echo "📋 Next steps:"
echo "1. Create a new repository on GitHub"
echo "2. Run: git remote add origin https://github.com/your-username/your-repo-name.git"
echo "3. Run: git push -u origin main"
echo "4. Go to render.com and create a new Blueprint from your GitHub repo"
echo ""
echo "🔗 Your app will be available at: https://your-app-name.onrender.com"