#!/bin/bash

# Start script for Render deployment

# Set environment variables
export PYTHONPATH=/app
export PORT=${PORT:-8000}

# Create necessary directories
mkdir -p training_data static uploads temp

# Download NLTK data if needed
python -c "
import nltk
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')
"

# Start the FastAPI application
exec python main.py