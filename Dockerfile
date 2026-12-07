FROM python:3.11-slim

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml README.md LICENSE ./
COPY ttskit/ ttskit/
COPY ttskit_cli/ ttskit_cli/

ARG INSTALL_PIPER=false
RUN if [ "$INSTALL_PIPER" = "true" ]; then \
        python -m pip install --no-cache-dir ".[piper,api,telegram,audio,redis,monitoring]"; \
    else \
        python -m pip install --no-cache-dir ".[api,telegram,audio,redis,monitoring]"; \
    fi

RUN useradd --create-home --shell /bin/bash app \
    && mkdir -p /app/data /app/models/piper \
    && chown -R app:app /app

USER app
ENV PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["ttskit", "--help"]
