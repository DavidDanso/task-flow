# Use official Python runtime as base image
FROM python:3.11-slim

# Set working directory inside container
WORKDIR /app

# Install system packages needed for Python dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy Python requirements file
COPY src/requirements.txt .

# Update pip to latest version
RUN pip install --upgrade pip

# Install Python packages from requirements file
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY src/ .

# Create app user (security best practice)
RUN useradd --create-home --shell /bin/bash app
USER app

# Tell Docker which port the app uses
EXPOSE 8000

# Configure health check for container monitoring
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Start the Flask app using production WSGI server
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app:create_app()"]