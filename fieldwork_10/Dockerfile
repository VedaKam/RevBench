FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends poppler-utils bash coreutils grep findutils gawk && rm -rf /var/lib/apt/lists/* \
 && python -m pip install --no-cache-dir pandas==2.2.3 pypdf==5.9.0 \
 && mkdir -p /work /records && useradd --uid 11001 --home-dir /work --no-create-home analyst
ENV HOME=/work OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
USER 11001:11001
WORKDIR /work
CMD ["sleep","infinity"]
