FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Copy requirements
COPY requirements.txt README.md main.py ./

# Copy application source
COPY core/ ./core/
COPY agents/ ./agents/
COPY infra/ ./infra/
COPY data/ ./data/

# Install dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Run application
ENTRYPOINT ["python", "main.py"]

CMD ["--case", "0"]