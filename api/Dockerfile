# İlanOkur API imajı. İki hedef var:
#   servis  -> docker compose'daki "api" servisi (root olmayan kullanıcıyla çalışır)
#   araclar -> testler, değerlendirme ve ölçüm betikleri için (pytest dahil)
FROM python:3.13.18-slim AS temel
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ app/

FROM temel AS araclar
COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt

FROM temel AS servis
RUN useradd --create-home --uid 10001 uygulama
USER uygulama
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
