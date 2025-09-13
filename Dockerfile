# Use Debian as the base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies including libxrender1
RUN apt-get update && apt-get install -y \
    libxrender1 \
    libxext6 \
    libfontconfig1 \
    libfreetype6 \
    libjpeg62-turbo \
    libpng16-16 \
    libtiff5 \
    libopenjp2-7 \
    libwebp6 \
    libharfbuzz0b \
    libfribidi0 \
    libxcb1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app.py .

# Expose port 5000 (as specified in FastHTML docs)
EXPOSE 5000

# Run the application
CMD ["python", "app.py"]
