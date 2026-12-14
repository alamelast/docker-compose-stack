FROM python:3.12-slim

# Evita archivos .pyc y fuerza salida de logs sin búfer en tiempo real
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app
RUN groupadd --gid 10001 bici && \
    useradd --uid 10001 --gid bici --shell /usr/sbin/nologin --create-home bici
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY --chown=10001:10001 app.py .
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)" || exit 1
CMD ["python", "app.py"]