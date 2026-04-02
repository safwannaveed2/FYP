FROM python:3.10-slim

WORKDIR /app

# Install spatial index and other deps needed by osmnx
RUN apt-get update && apt-get install -y \
    libspatialindex-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip
RUN pip install --no-cache-dir --default-timeout=100 -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
