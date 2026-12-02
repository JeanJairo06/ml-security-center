
#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUTPUT="reports/mvp05/concurrent_${STAMP}"

mkdir -p reports/mvp05
mkdir "$OUTPUT"

WEB="$(docker compose ps -q web)"
ML="$(docker compose ps -q inference)"

if [[ -z "$WEB" || -z "$ML" ]]; then
    echo "Los servicios deben estar activos."
    exit 1
fi

# Evidencia del entorno.

{
    echo "Experimento: MVP.05.04"
    echo "Condición: C01"
    echo "Fecha UTC: $(date -u --iso-8601=seconds)"

    git rev-parse HEAD
    git status --short

    uname -a
    lscpu
    free -m

    docker --version
    docker compose version
    docker compose ps

    docker info --format \
        'CPUs={{.NCPU}} RAM_bytes={{.MemTotal}}'

    docker inspect --format \
        '{{.Name}} image={{.Image}} memory={{.HostConfig.Memory}} nano_cpus={{.HostConfig.NanoCpus}}' \
        "$WEB" "$ML"

    sha256sum \
        benchmarks/benchmark_latency.py \
        benchmarks/benchmark_concurrency.py \
        benchmarks/run_concurrent.sh \
        compose.yaml \
        inference/requirements-lock.txt \
        inference/models/F03/manifest.json \
        inference/models/F03/model.joblib

} > "$OUTPUT/environment.txt"

# Monitorización Docker.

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

# Monitorización de la máquina virtual WSL.

TZ=UTC LC_ALL=C \
    vmstat -w -t 1 > "$OUTPUT/wsl_resources.txt" &

VMSTAT_PID=$!

cleanup() {

    rm -f "$OUTPUT/.monitor"

    kill "$VMSTAT_PID" 2>/dev/null || true

    wait "$VMSTAT_PID" 2>/dev/null || true
    wait "$MONITOR_PID" 2>/dev/null || true
}

trap cleanup EXIT

# Benchmark concurrente.

echo "Iniciando MVP.05.04"
echo "Directorio: $OUTPUT"

date -u --iso-8601=ns > "$OUTPUT/start.txt"

RESULT=0

docker run --rm \
    --pull never \
    --network ml-security-center_internal \
    --mount "type=bind,source=$PWD/benchmarks,target=/benchmarks,readonly" \
    -e PYTHONDONTWRITEBYTECODE=1 \
    python:3.13.15-slim-bookworm@sha256:2325bb286ec344af3e5898cc224b5844e2707ac6e26b1632516fd3edc84a5e26 \
    python /benchmarks/benchmark_concurrency.py \
    > "$OUTPUT/concurrency.json" \
    2> "$OUTPUT/benchmark.stderr.log" \
    || RESULT=$?

date -u --iso-8601=ns > "$OUTPUT/end.txt"

cleanup
trap - EXIT

echo "$RESULT" > "$OUTPUT/exit_code.txt"

(
    cd "$OUTPUT"

    sha256sum \
        environment.txt \
        resources.tsv \
        wsl_resources.txt \
        concurrency.json \
        benchmark.stderr.log \
        start.txt \
        end.txt \
        exit_code.txt \
        > SHA256SUMS
)

echo "Resultados: $OUTPUT"
echo "Código de salida: $RESULT"

exit "$RESULT"
