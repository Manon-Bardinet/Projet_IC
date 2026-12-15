# Image de base : Python 3.12 sur Debian, disponible pour Intel/AMD (amd64) et ARM (arm64, Mac M1/M2…)
FROM python:3.12-slim

# curl : utilisé par nos scripts bash pour appeler les API
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

# uv, copié depuis son image officielle
COPY --from=ghcr.io/astral-sh/uv:0.12 /uv /uvx /bin/

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

# 1) Les dépendances d'abord : cette étape reste en cache tant que pyproject.toml et uv.lock ne changent pas
COPY pyproject.toml uv.lock .python-version README.md ./
RUN uv sync --frozen --no-install-project --no-dev

# 2) Puis le code du projet
COPY . .
RUN uv sync --frozen --no-dev && chmod +x scripts/*.sh run.sh

# Streamlit accessible depuis l'extérieur du conteneur, sans ouvrir de navigateur
ENV PATH="/app/.venv/bin:$PATH" \
    DATA_DIR=/app/data \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
    STREAMLIT_SERVER_HEADLESS=true

EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s \
    CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Le même script qu'en local lance l'appli et la mise à jour des prix
CMD ["./run.sh"]