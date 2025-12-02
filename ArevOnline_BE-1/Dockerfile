## ---- Build deps ----
#FROM python:3.12-slim AS base
#ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
#RUN apt-get update && apt-get install -y --no-install-recommends \
#    build-essential default-libmysqlclient-dev curl ca-certificates \
# && rm -rf /var/lib/apt/lists/*
#WORKDIR /app
#COPY requirements.txt /app/requirements.txt
#RUN pip install --no-cache-dir --upgrade pip wheel && \
#    pip install --no-cache-dir -r requirements.txt
#
## ---- Runtime ----
#FROM python:3.12-slim AS runtime
#ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
#RUN adduser --disabled-password --gecos "" appuser && \
#    apt-get update && apt-get install -y --no-install-recommends tini netcat-traditional \
# && rm -rf /var/lib/apt/lists/*
#WORKDIR /app
#COPY --from=base /usr/local/lib/python3.12 /usr/local/lib/python3.12
#COPY --from=base /usr/local/bin /usr/local/bin
#COPY . /app
#COPY docker/entrypoint.sh /entrypoint.sh
#RUN chmod +x /entrypoint.sh && mkdir -p /vol/static /vol/media && chown -R appuser:appuser /vol
#USER appuser
#ENV DJANGO_SETTINGS_MODULE=Arev_CSBE.settings
#ENTRYPOINT ["/usr/bin/tini","--"]
#CMD ["/entrypoint.sh"]

#
# syntax=docker/dockerfile:1.6
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PIP_ROOT_USER_ACTION=ignore
WORKDIR /app

# Outils nécessaires pour télécharger l'asset privé
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*\
    && apt-get update && apt-get install -y \
    default-libmysqlclient-dev \
    build-essential \
    pkg-config

# installation des dependnaces
COPY arev_CSBE/requirement.in /tmp/requirement.in
COPY django_tags_app-0.1.0-py3-none-any.whl /tmp/django_tags_app-0.1.0-py3-none-any.whl

RUN set -euo pipefail \
    && pip install --no-cache-dir -r /tmp/requirement.in \
    && pip install --no-cache-dir /tmp/django_tags_app-0.1.0-py3-none-any.whl \
    && rm -f /tmp/django_tags_app-0.1.0-py3-none-any.whl /tmp/requirement.in

# Copier le code
COPY arev_CSBE/ /app/

# Dossier des logs (si nécessaire)
RUN mkdir -p /app/save

EXPOSE 5870

VOLUME ["/app/save"]

# Django : bind sur 0.0.0.0 et log du jour
CMD ["bash","-lc","python manage.py runserver 0.0.0.0:5870 | tee -a ./save/$(date +'%Y-%m-%d')_trace.log"]

