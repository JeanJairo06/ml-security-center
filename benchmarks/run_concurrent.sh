#!/usr/bin/env bash

set -euo pipefail
cd "$(dirname "$0")/.."

HISTORY="reports/mvp05/concurrent_20261202T053322Z"
STATE="reports/mvp05/concurrent_reanudacion"
CLIENT_IMAGE="python:3.13.15-slim-bookworm@sha256:2325bb286ec344af3e5898cc224b5844e2707ac6e26b1632516fd3edc84a5e26"
CLIENT_NAME="ml-security-center-mvp0504"

mkdir -p "$STATE"
exec 9>"$STATE/.lock"
flock -n 9 || { echo "MVP.05.04 ya está activo." >&2; exit 1; }

# Un cliente sobreviviente debe haber salido antes de admitir otra sesión.
if [[ -n "$(docker ps -aq --filter "name=^/${CLIENT_NAME}$")" ]]; then
    echo "Todavía existe un cliente de una sesión anterior." >&2
    exit 1
fi
WEB="$(docker compose ps -q web)"
ML="$(docker compose ps -q inference)"
for service in "$WEB" "$ML"; do
    [[ -n "$service" ]]
    [[ "$(docker inspect --format '{{.State.Health.Status}}' "$service")" == healthy ]]
done

SEGMENT="$(mktemp -d "$STATE/sesion_$(date -u +%Y%m%dT%H%M%SZ)_XXXXXX")"
{
    echo "Experimento: MVP.05.04"
    echo "Condición: C01"
    date -u --iso-8601=ns
    git rev-parse HEAD
    git status --short
    uname -a
    LC_ALL=C lscpu
    LC_ALL=C free -m
    docker --version
    docker compose version
    docker compose ps
    docker info --format 'CPUs={{.NCPU}} RAM_bytes={{.MemTotal}}'
    docker inspect --format \
        '{{.Name}} image={{.Image}} memory={{.HostConfig.Memory}} nano_cpus={{.HostConfig.NanoCpus}}' \
        "$WEB" "$ML"
    sha256sum benchmarks/benchmark_latency.py benchmarks/benchmark_concurrency.py \
        benchmarks/run_concurrent.sh compose.yaml inference/requirements-lock.txt \
        inference/models/F03/manifest.json inference/models/F03/model.joblib
    printf 'Imagen del cliente: %s\n' "$CLIENT_IMAGE"
    docker image inspect --format 'ID del cliente: {{.Id}}' "$CLIENT_IMAGE"
} > "$SEGMENT/environment.txt"

PIDS=()
RUNNER=""
WSL_MONITOR_PID=""
RESULT=1
MONITOR="$SEGMENT/.monitor"

stop_client() {
    if [[ -s "$SEGMENT/.cid" ]]; then
        docker kill --signal TERM "$(cat "$SEGMENT/.cid")" >/dev/null 2>&1 || true
    fi
}

cleanup() {
    if [[ -n "$RUNNER" ]] && kill -0 "$RUNNER" 2>/dev/null; then
        # La creación del contenedor puede seguir en curso al recibir la señal.
        for _ in {1..30}; do
            [[ -s "$SEGMENT/.cid" ]] && break
            kill -0 "$RUNNER" 2>/dev/null || break
            sleep 0.2
        done
        stop_client
        wait "$RUNNER" 2>/dev/null || true
    fi
    rm -f -- "$MONITOR" "$SEGMENT/.cid"
    if [[ -n "$WSL_MONITOR_PID" ]]; then
        kill "$WSL_MONITOR_PID" 2>/dev/null || true
    fi
    # Docker y PowerShell pueden terminar una muestra tras retirar el marcador.
    for pid in "${PIDS[@]}"; do wait "$pid" 2>/dev/null || true; done
    date -u --iso-8601=ns > "$SEGMENT/end.txt"
    printf '%s\n' "$RESULT" > "$SEGMENT/exit_code.txt"
    (
        cd "$SEGMENT"
        find . -maxdepth 1 -type f ! -name '.*' ! -name SHA256SUMS -print0 \
            | sort -z | xargs -0 -r sha256sum > .SHA256SUMS.tmp
        mv -- .SHA256SUMS.tmp SHA256SUMS
        sha256sum --status -c SHA256SUMS
    )
}

trap cleanup EXIT
trap 'RESULT=130; exit "$RESULT"' INT
trap 'RESULT=143; exit "$RESULT"' TERM HUP

printf 'timestamp_utc\tcontainer\tcpu\tmemory\tmemory_pct\tpids\n' > "$SEGMENT/resources.tsv"
touch "$MONITOR"
monitor_docker() {
    local timestamp
    while [[ -f "$MONITOR" ]]; do
        timestamp="$(date -u --iso-8601=ns)"
        timeout 10 docker stats --no-stream \
            --format "$timestamp\t{{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}\t{{.PIDs}}" \
            "$WEB" "$ML" >> "$SEGMENT/resources.tsv"
        sleep 1
    done
}
monitor_docker 9>&- 2>"$SEGMENT/docker_monitor.stderr.log" &
PIDS+=("$!")
TZ=UTC LC_ALL=C vmstat -w -t 1 9>&- > "$SEGMENT/wsl_resources.txt" 2>"$SEGMENT/wsl_monitor.stderr.log" &
WSL_MONITOR_PID="$!"
PIDS+=("$WSL_MONITOR_PID")

WINDOWS_MARKER="$(wslpath -w "$PWD/$MONITOR")"
WINDOWS_MARKER="${WINDOWS_MARKER//\'/\'\'}"
WINDOWS_COMMAND=$(cat <<'POWERSHELL'
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
'timestamp_utc,cpu_pct,available_memory_mb'
while (Test-Path -LiteralPath $marker) {
    $cpu = (Get-CimInstance Win32_PerfFormattedData_PerfOS_Processor -Filter "Name='_Total'" -OperationTimeoutSec 5).PercentProcessorTime
    $memory = (Get-CimInstance Win32_OperatingSystem -OperationTimeoutSec 5).FreePhysicalMemory
    if ($null -eq $cpu -or $null -eq $memory) { throw 'Contadores de Windows no disponibles' }
    '{0:o},{1},{2}' -f [DateTime]::UtcNow, $cpu, [math]::Floor($memory / 1024)
    Start-Sleep -Seconds 1
}
POWERSHELL
)
ENCODED_COMMAND="$(printf "\$marker = '%s'\n%s\n" "$WINDOWS_MARKER" "$WINDOWS_COMMAND" | iconv -f UTF-8 -t UTF-16LE | base64 -w0)"
powershell.exe -NoProfile -NonInteractive -EncodedCommand "$ENCODED_COMMAND" \
    9>&- > "$SEGMENT/windows_resources.csv" 2>"$SEGMENT/windows_monitor.stderr.log" &
PIDS+=("$!")

monitors_alive() {
    local pid
    for pid in "${PIDS[@]}"; do kill -0 "$pid" 2>/dev/null || return 1; done
}
monitor_ready() {
    [[ "$(wc -l < "$SEGMENT/resources.tsv")" -ge 3 ]] \
        && [[ "$(wc -l < "$SEGMENT/wsl_resources.txt")" -ge 4 ]] \
        && [[ "$(wc -l < "$SEGMENT/windows_resources.csv")" -ge 2 ]]
}
for _ in {1..15}; do
    monitors_alive || break
    monitor_ready && break
    sleep 1
done
if ! monitors_alive || ! monitor_ready; then
    echo "No hay monitorización simultánea de Windows, WSL y Docker." >&2
    exit 1
fi

PREFLIGHT_START="$(date -u --iso-8601=ns)"
sleep 12
PREFLIGHT_END="$(date -u --iso-8601=ns)"
monitors_alive
PYTHONPATH="$PWD/benchmarks" python3 - "$HISTORY" "$SEGMENT" "$PREFLIGHT_START" "$PREFLIGHT_END" \
    > "$SEGMENT/preflight.json" <<'PYTHON'
import json
import sys
from pathlib import Path

from benchmark_concurrency import compare_conditions, load_history, verify_monitoring

historical, segment = map(Path, sys.argv[1:3])
interval = dict(zip(("started_utc", "ended_utc"), sys.argv[3:]))
report, historical_hash = load_history(historical)
environment_hash = compare_conditions(historical / "environment.txt", segment / "environment.txt")
coverage = verify_monitoring(segment, interval, max_gap=8)
print(json.dumps({
    **interval,
    "historical_windows": len(report["runs"]),
    "historical_manifest_sha256": historical_hash,
    "environment_sha256": environment_hash,
    "monitoring": coverage,
}, indent=2))
PYTHON
echo "MVP.05.04 | entorno y monitorización verificados"

date -u --iso-8601=ns > "$SEGMENT/start.txt"
echo "MVP.05.04 | evidencias en $SEGMENT"
docker run --rm --name "$CLIENT_NAME" --cidfile "$PWD/$SEGMENT/.cid" \
    --pull never --network ml-security-center_internal \
    --mount "type=bind,source=$PWD/benchmarks,target=/benchmarks,readonly" \
    --mount "type=bind,source=$PWD/$HISTORY,target=/historical,readonly" \
    --mount "type=bind,source=$PWD/$STATE,target=/state" \
    --user "$(id -u):$(id -g)" \
    -e PYTHONDONTWRITEBYTECODE=1 "$CLIENT_IMAGE" \
    python /benchmarks/benchmark_concurrency.py /historical /state "/state/$(basename "$SEGMENT")" \
    9>&- &
RUNNER=$!

while kill -0 "$RUNNER" 2>/dev/null; do
    if ! monitors_alive; then
        echo "Monitorización interrumpida. Deteniendo la sesión." >&2
        exit 1
    fi
    sleep 1
done
RESULT=0
wait "$RUNNER" || RESULT=$?
RUNNER=""
trap - EXIT
cleanup
exit "$RESULT"
