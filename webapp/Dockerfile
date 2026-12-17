# Build only from the allowlisted, self-contained staging directory created
# by deploy_cloudrun.sh --stage-only. Do not build from the full NERO archive.
FROM python:3.13-slim-trixie
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
WORKDIR /opt/nero
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 nero
COPY webapp/requirements.txt /opt/nero/webapp/requirements.txt
RUN python -m pip install --no-cache-dir -r webapp/requirements.txt
COPY bin/ /opt/nero/bin/
COPY entropy_calibration/ /opt/nero/entropy_calibration/
COPY webapp/ /opt/nero/webapp/
WORKDIR /opt/nero/webapp
RUN chmod 755 /opt/nero/bin/nero_new \
    && python -c 'from engine import ROOT, DEFAULT_MODEL, binary_check, FullProfileModel; binary_check(ROOT / "bin" / "nero_new"); assert FullProfileModel(DEFAULT_MODEL).calibration is not None; from examples import load_examples; assert len(load_examples()) == 4'
USER nero
EXPOSE 8080
CMD ["sh", "-c", "exec python -m uvicorn app:app --host 0.0.0.0 --port ${PORT:-8080} --workers 1"]
