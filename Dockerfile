# docker build -t blk-hacking-ind-{name-lastname} .
# docker run -d -p 5477:5477 blk-hacking-ind-{name-lastname}

# Using python:3.12-slim (Debian Bookworm slim variant)
# Chosen for: minimal attack surface, small image size (~50MB vs ~1GB for full),
# official Python support, and broad compatibility with PyPI wheels.
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install system dependencies (minimal — only what psutil needs to compile)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies first (layer cache optimization)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY app/ ./app/

# Expose the required port
EXPOSE 5477

# Run with uvicorn — single worker is fine for the challenge scope;
# increase workers for production load
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "5477"]
