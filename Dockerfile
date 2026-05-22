FROM python:3.14-slim
WORKDIR /app

# Install dependencies first — this layer is cached unless requirements.txt changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy only the files needed to run the API
COPY api.py .
COPY app/ app/

# Run as non-root. Port 8000 is non-privileged (only ports below 1024 require root).
RUN useradd --no-create-home appuser && chown -R appuser /app
USER appuser

EXPOSE 8000
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]