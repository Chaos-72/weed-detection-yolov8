# Use a small python base image
FROM python:3.11-slim

# Prevent python from writing .pyc files and enable buffered logging
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install minimum system dependecies for ONNX Runtime

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      libgomp1 \
 && rm -rf /var/lib/apt/lists/*

# ===== Old ====
#  RUN apt-get update \
#  && apt-get install -y --no-install-recommends \
#       libgl1 \
#       libglib2.0-0 \
#  && rm -rf /var/lib/apt/lists/*

# Copy dependencies file first so Docker can cache the install layer
COPY requirements_api.txt .

RUN python -m pip install --no-cache-dir -r requirements_api.txt

# RUN python -m pip install --upgrade pip && \
#     pip install --no-cache-dir -r requirements_api.txt

# Copy application code and model files
COPY . .

# Expose the port the FastA PI app will use
EXPOSE 8000

# Start the FastAPI app with uvicorn
CMD ["uvicorn", "app.api:app", "--host", "0.0.0.0", "--port", "8000"]
