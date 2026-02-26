FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p data/raw_docs data/vector_store logs

# Expose ports for Streamlit and Flask
EXPOSE 8501 5000

# Default command (can be overridden)
CMD ["streamlit", "run", "src/app.py", "--server.address=0.0.0.0"]
