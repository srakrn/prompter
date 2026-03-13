FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py .
COPY templates/ ./templates/
COPY static/ ./static/

# Create data directory for persistent storage (scripts.json, etc.)
RUN mkdir -p /app/data

# Declare /app/data as a volume so it can be bind-mounted
VOLUME ["/app/data"]

# Expose port
EXPOSE 5001

# Run the application
CMD ["python", "app.py"]
