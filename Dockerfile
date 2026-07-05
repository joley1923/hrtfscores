# AutoContent Studio Dockerfile
# Multi-stage build for backend and frontend

# ==================== BACKEND STAGE ====================
FROM python:3.11-slim as backend

WORKDIR /app/backend

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY app/backend/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code
COPY app/backend/ .
COPY config/ ../config/

# Create directories for assets
RUN mkdir -p /app/assets/audio /app/assets/media

# Expose backend port
EXPOSE 8000

# ==================== FRONTEND STAGE ====================
FROM python:3.11-slim as frontend

WORKDIR /app/frontend

# Install Streamlit
RUN pip install streamlit

# Copy frontend code
COPY app/frontend/ .

# Expose frontend port
EXPOSE 8501

# ==================== COMBINED STAGE ====================
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip install --no-cache-dir fastapi uvicorn python-dotenv requests pydantic pydub ffmpeg-python beautifulsoup4 lxml selenium webdriver-manager python-multipart httpx streamlit

# Copy all code
COPY app/ ./app/
COPY config/ ./config/

# Create directories for assets
RUN mkdir -p /app/assets/audio /app/assets/media

# Expose ports
EXPOSE 8000 8501

# Health check
HEALTHCHECK --interval=30s --timeout=3s \
    CMD curl -f http://localhost:8000/ || exit 1

# Default command: run both backend and frontend
CMD sh -c "cd /app/backend && uvicorn main:app --host 0.0.0.0 --port 8000 & \
    cd /app/frontend && streamlit run app.py --server.port=8501 --server.address=0.0.0.0"
