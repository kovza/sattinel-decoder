# The decoder service in a container.
# Build it with the commit it is built from:
#   docker build --build-arg SERVICE_COMMIT=$(git rev-parse HEAD) -t sattinel-decoder .

FROM python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14

WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    PATH=/app/.venv/bin:$PATH \
    UV_PYTHON_DOWNLOADS=never

# Exactly what uv.lock pins, without the development tools.
RUN python -m pip install --no-cache-dir uv==0.11.11
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache --compile-bytecode

COPY LICENSE ./
COPY src ./src

# The commit this image is built from. "unknown" when the build is not told.
ARG SERVICE_COMMIT=unknown
ENV SERVICE_COMMIT=$SERVICE_COMMIT

# An ordinary user with no rights over the files above.
USER 10001:10001

# Listens on PORT when the host sets it, and on 8000 when it does not.
EXPOSE 8000
CMD ["sh", "-c", "exec uvicorn sattinel_decoder.app:app --host 0.0.0.0 --port ${PORT:-8000}"]
