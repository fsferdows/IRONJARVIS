# JARVIS AGI Docker Support

# Use an official Python runtime as a parent image
FROM python:3.9-slim-bullseye

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DEBIAN_FRONTEND=noninteractive

# Set work directory
WORKDIR /app

# Install system dependencies required for scientific packages and macOS/Linux bridging
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ffmpeg \
    libavcodec-extra \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Ollama dependency for local execution inside the cluster (Optional)
# RUN curl -fsSL https://ollama.com/install.sh | sh

# Upgrade pip and install core dependencies
COPY requirements.txt /app/
# If requirements.txt doesn't exist natively or fails, we fall back to manual explicit installs
RUN pip install --upgrade pip setuptools wheel && \
    pip install numpy scipy pandas matplotlib seaborn scikit-learn moviepy imageio-ffmpeg pydantic==2.8.2 llama-index-core==0.10.0 chromadb llama-index llama-index-llms-ollama || \
    echo "Fallback to installing from explicit listing if requirements.txt failed"

# We copy the entire Jarvis 2 directory into /app
# Note: we exclude the venv_fresh directory via .dockerignore
COPY . /app/

# Fallback explicit install just in case requirements.txt was incomplete
RUN pip install flask requests beautifulsoup4 python-dotenv rich selenium webdriver-manager pydantic fastapi uvicorn

# Expose ports that Jarvis might use (e.g., standard Flask/FastAPI ports)
EXPOSE 5000 8000

# Command to run Jarvis
CMD ["python", "fsferdows.py"]
