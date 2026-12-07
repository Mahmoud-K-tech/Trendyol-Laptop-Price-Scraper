# Multi-stage build for optimized production image
FROM python:3.11-slim as base

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Development stage
FROM base as development

COPY . .

# Set environment for development
ENV PYTHONUNBUFFERED=1
ENV LOG_LEVEL=DEBUG

CMD ["scrapy", "crawl", "trendyol_laptops"]

# Production stage
FROM base as production

# Copy only necessary files from development stage
COPY src/ ./src/
COPY trendyol_scraper/ ./trendyol_scraper/
COPY scrapy.cfg .

# Set environment for production
ENV PYTHONUNBUFFERED=1
ENV LOG_LEVEL=INFO

# Non-root user for security
RUN useradd -m -u 1000 scraper && \
    chown -R scraper:scraper /app

USER scraper

CMD ["scrapy", "crawl", "trendyol_laptops"]
