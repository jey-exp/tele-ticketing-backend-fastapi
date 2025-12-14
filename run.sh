#!/bin/bash

# Activate virtual environment
source venv/bin/activate

# Run the FastAPI application
uvicorn app.main:app --host 0.0.0.0 --port 3000 --reload
