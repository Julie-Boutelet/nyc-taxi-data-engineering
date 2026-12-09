
# ==========================================
# BASE IMAGE
# ==========================================

FROM python:3.11-slim-bookworm

WORKDIR /app

# ==========================================
# SYSTEM DEPENDENCIES
# ==========================================

RUN apt-get update && apt-get install -y \
    openjdk-17-jre-headless \
    gcc \
    g++ \
    libgeos-dev \
    libproj-dev \
    proj-data \
    proj-bin \
    libgdal-dev \
    && rm -rf /var/lib/apt/lists/*

# ==========================================
# JAVA CONFIGURATION
# ==========================================

ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH="${JAVA_HOME}/bin:${PATH}"

# ==========================================
# PYTHON DEPENDENCIES
# ==========================================

COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ==========================================
# STREAMLIT APPLICATION
# ==========================================

COPY streamlit/ /app/streamlit/

# ==========================================
# ENVIRONMENT
# ==========================================

ENV PYTHONUNBUFFERED=1

EXPOSE 8501

# ==========================================
# START APPLICATION
# ==========================================

CMD ["streamlit", "run", "streamlit/app.py", \
     "--server.address=0.0.0.0", \
     "--server.port=8501"]
