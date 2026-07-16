FROM python:3.12-alpine

# Copiar uv desde su imagen oficial
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Forzamos a uv a crear el entorno virtual fuera de /app
ENV UV_PROJECT_ENVIRONMENT=/venv
# Aseguramos que el contenedor use el python de ese entorno por defecto
ENV PATH="/venv/bin:$PATH"

WORKDIR /app

# Copiar archivos de dependencias e instalar
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev

# Copiar el resto del código
COPY . .

EXPOSE 8000

# Ahora llamamos a python directamente (gracias a que modificamos el PATH)
CMD ["python", "server.py"]
