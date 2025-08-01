FROM python:3.11-slim-bullseye

WORKDIR /empire

# Install minimal dependencies
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Copy only necessary files
COPY services/ ./services/
COPY docker/requirements_empire.txt .

# Install Python dependencies
RUN pip3 install --no-cache-dir --upgrade pip && \
    pip3 install --no-cache-dir -r requirements_empire.txt

# Create directories
RUN mkdir -p /empire_data /logs

# Set environment variables
ENV EMPIRE_LOG_PATH=/logs/empire.log
ENV PYTHONPATH=/empire

# Startup command
CMD ["python3", "-m", "services.ClutterBot"]
