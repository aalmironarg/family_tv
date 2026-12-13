FROM python:3.11-slim
WORKDIR /opt/familytv
COPY backend/requirements-test.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && useradd -m -u 1000 familia && mkdir -p resultados/pg-piloto && chown -R familia:familia resultados && chmod 700 resultados/pg-piloto
COPY --chown=familia:familia backend/ backend/
COPY --chown=familia:familia familytv/ familytv/
COPY --chown=familia:familia ejemplos/lecturas.json ejemplos/lecturas.json
USER familia
CMD ["python", "-B", "-m", "backend.red"]
