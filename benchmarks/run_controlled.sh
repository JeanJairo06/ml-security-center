
#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

CONDITION="${1:-C01}"

case "$CONDITION" in
    C01|C02) ;;
    *)
        echo "Condición inválida. Utilizar C01 o C02."
        exit 1
        ;;
esac

STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUTPUT="reports/mvp05/${CONDITION}_${STAMP}"

mkdir -p reports/mvp05
mkdir "$OUTPUT"

WEB="$(docker compose ps -q web)"
ML="$(docker compose ps -q inference)"

if [[ -z "$WEB" || -z "$ML" ]]; then
    echo "Los servicios deben estar activos."
    exit 1
fi

# Registrar condiciones experimentales.

{
    echo "Condición: $CONDITION"
    echo "Fecha UTC: $(date -u --iso-8601=seconds)"

    echo "=== Versionamiento ==="
    git rev-parse HEAD
    git status --short

    echo "=== Sistema operativo ==="
    uname -a
    cat /etc/os-release

    echo "=== Procesador ==="
    lscpu

    echo "=== Memoria disponible ==="
    free -m

    echo "=== Docker ==="
    docker --version
    docker compose version

    docker info --format \
        'CPUs={{.NCPU}} RAM_bytes={{.MemTotal}}'

    echo "=== Contenedores ==="
    docker compose ps

    docker inspect --format \
        '{{.Name}} image={{.Image}} memory={{.HostConfig.Memory}} nano_cpus={{.HostConfig.NanoCpus}}' \
        "$WEB" "$ML"

    echo "=== Integridad ==="
    sha256sum \
        benchmarks/benchmark_latency.py \
        compose.yaml \
        inference/requirements-lock.txt \
        inference/models/F03/manifest.json \
        inference/models/F03/model.joblib

} > "$OUTPUT/environment.txt"

# Monitorización de recursos.

printf 'timestamp_utc\tcontainer\tcpu\tmemory\tmemory_pct\tpids\n' \
    > "$OUTPUT/resources.tsv"

touch "$OUTPUT/.monitor"

monitor() {
    while [[ -f "$OUTPUT/.monitor" ]]; do

        timestamp="$(date -u --iso-8601=ns)"

        docker stats --no-stream \
            --format "$timestamp\t{{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}\t{{.PIDs}}" \
            "$WEB" "$ML" \
            >> "$OUTPUT/resources.tsv"

        sleep 1

    done
}

monitor &
MONITOR_PID=$!

cleanup() {
    rm -f "$OUTPUT/.monitor"
    wait "$MONITOR_PID" 2>/dev/null || true
}

trap cleanup EXIT

# Ejecutar exactamente el benchmark anterior.

echo "Iniciando evaluación: $CONDITION"

date -u --iso-8601=ns > "$OUTPUT/start.txt"

RESULT=0

docker run --rm -i \
    --pull never \
    --network ml-security-center_internal \
    python:3.13.15-slim-bookworm@sha256:2325bb286ec344af3e5898cc224b5844e2707ac6e26b1632516fd3edc84a5e26 \
    python - \
    < benchmarks/benchmark_latency.py \
    > "$OUTPUT/latency.json" || RESULT=$?

date -u --iso-8601=ns > "$OUTPUT/end.txt"

cleanup
trap - EXIT

echo "$RESULT" > "$OUTPUT/exit_code.txt"

(
    cd "$OUTPUT"

    sha256sum \
        environment.txt \
        resources.tsv \
        latency.json \
        start.txt \
        end.txt \
        exit_code.txt \
        > SHA256SUMS
)

echo "Resultados: $OUTPUT"
echo "Código de salida: $RESULT"

exit "$RESULT"
