FROM python:3.14-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
# Run as non-root. Port 8000 is non-privileged (only ports below 1024 require root).
RUN useradd --no-create-home appuser && chown -R appuser /app
USER appuser
EXPOSE 8000
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]