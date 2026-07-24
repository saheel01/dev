# Python 3.12 so psycopg2-binary==2.9.9 installs from a prebuilt wheel
# (no gcc/pg_config needed at build time)
FROM python:3.12-slim

# Don't buffer stdout/stderr; don't write .pyc files
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Install deps first (layer caching: only re-runs when requirements change)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

# Copy the rest of the app
COPY . .

# Gunicorn listens on 8000 inside the container
EXPOSE 8000

# Adjust "wsgi:app" if your Flask object has a different name
CMD ["gunicorn", "--workers", "3", "--bind", "0.0.0.0:8000", "wsgi:app"]
