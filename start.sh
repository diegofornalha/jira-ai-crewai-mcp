#!/bin/bash
# Start script for JIRA AI CrewAI Enhanced

echo "🚀 Starting JIRA AI CrewAI Enhanced..."

# Start FastAPI in background
echo "Starting FastAPI server..."
python app.py &
FASTAPI_PID=$!

# Wait for FastAPI to be ready
echo "Waiting for FastAPI to be ready..."
sleep 5

# Check if FastAPI is running
if ! kill -0 $FASTAPI_PID 2>/dev/null; then
    echo "❌ FastAPI failed to start"
    exit 1
fi

# Start Streamlit
echo "Starting Streamlit UI..."
streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0 &
STREAMLIT_PID=$!

echo "✅ All services started!"
echo "   FastAPI: http://localhost:8000"
echo "   Streamlit: http://localhost:8501"
echo "   API Docs: http://localhost:8000/docs"

# Keep the script running
wait $FASTAPI_PID $STREAMLIT_PID