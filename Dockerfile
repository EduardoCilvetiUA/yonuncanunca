FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set work directory
WORKDIR /app

# Install dependencies
COPY requirements.txt /app/
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Copy project
COPY . /app/

# Expose port
EXPOSE 8000

# Run migrations and start server
CMD python manage.py makemigrations && \
    python manage.py migrate && \
    python manage.py loaddata game/fixtures/questions.json || true && \
    daphne -b 0.0.0.0 -p 8000 yo_nunca.asgi:application