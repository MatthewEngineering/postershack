FROM docker.io/library/python:3.11-slim

WORKDIR /app

# Install Python deps first (layer-cached until requirements change)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py gallery.py limits.py storage.py ./

# Images and usage counts live in /data (a volume); the app runs as an ordinary user.
RUN useradd --uid 1000 --no-create-home app && install -d -o app -g app /data
USER app

ENV DATA_DIR=/data
ENV HOME=/tmp
ENV PYTHONUNBUFFERED=1
# Gradio must bind to 0.0.0.0 inside a container
ENV GRADIO_SERVER_NAME=0.0.0.0
ENV GRADIO_SERVER_PORT=7860
ENV GRADIO_ANALYTICS_ENABLED=False
EXPOSE 7860

CMD ["python", "app.py"]
