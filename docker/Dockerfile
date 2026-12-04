
FROM python:3.11-slim-bookworm

USER root

# Install Java required by PySpark
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       openjdk-17-jre-headless \
       curl \
    && rm -rf /var/lib/apt/lists/*

# Java and Python environment
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH="${JAVA_HOME}/bin:${PATH}"
ENV PYSPARK_PYTHON=python3
ENV PYTHONUNBUFFERED=1

# Working directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy project files into the image
COPY . .

# Default command (overridden by Docker Compose)
CMD ["spark-submit", "src/transformations/silver_transformation.py"]
