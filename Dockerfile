# FROM python:3.12-slim

# WORKDIR /app

# RUN apt-get update && \
#     apt-get install -y --no-install-recommends \
#         gcc \
#         libpq-dev \
#         libjpeg-dev \
#         zlib1g-dev \
#     && rm -rf /var/lib/apt/lists/*

# COPY requirements.txt .

# RUN pip install --no-cache-dir -r requirements.txt

# COPY . .

# EXPOSE 8000

# CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]



# ----------------------------------------------------
# Base Image
# ----------------------------------------------------
FROM python:3.12-slim

# ----------------------------------------------------
# Environment Variables
# ----------------------------------------------------
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# ----------------------------------------------------
# Working Directory
# ----------------------------------------------------
WORKDIR /app

# ----------------------------------------------------
# Install Linux Dependencies
# ----------------------------------------------------
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        gcc \
        g++ \
        build-essential \
        libpq-dev \
        libjpeg-dev \
        zlib1g-dev \
        curl && \
    rm -rf /var/lib/apt/lists/*

# ----------------------------------------------------
# Copy Requirements
# ----------------------------------------------------
COPY requirements.txt .

# ----------------------------------------------------
# Install Python Packages
# ----------------------------------------------------
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ----------------------------------------------------
# Copy Project
# ----------------------------------------------------
COPY . .

# ----------------------------------------------------
# Expose Port
# ----------------------------------------------------
EXPOSE 8000

# ----------------------------------------------------
# Start Application
# ----------------------------------------------------
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]