const DEFAULT_INTERVAL_MS = 2000;

export function initializeObservationRefresh({
    refreshButton,
    lastUpdated,
    refreshStatus,
    results,
    currentUrl,
    fetchPage,
    parsePage,
    intervalMs = DEFAULT_INTERVAL_MS,
    setTimer = globalThis.setInterval,
    clearTimer = globalThis.clearInterval,
    now = () => new Date(),
    formatTime = date => new Intl.DateTimeFormat(undefined, {
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit',
        timeZone: 'UTC',
    }).format(date),
}) {
    let active = true;
    let inFlight = false;
    let timerId = null;
    let currentResults = results;

    function renderControlState() {
        refreshButton.textContent = active
            ? 'Pausar actualización automática'
            : 'Reanudar actualización automática';
        refreshButton.setAttribute('aria-pressed', String(active));
        refreshStatus.textContent = active
            ? `Actualización automática activa · cada ${intervalMs / 1000} segundos.`
            : 'Actualización automática pausada.';
    }

    async function refresh() {
        if (!active || inFlight) {
            return;
        }

        inFlight = true;

        try {
            const response = await fetchPage(currentUrl());

            if (!response.ok) {
                throw new Error('Observation detail refresh failed');
            }

            const markup = await response.text();
            const nextResults = parsePage(markup);

            if (!active || !nextResults) {
                if (active) {
                    throw new Error('Observation results region missing');
                }

                return;
            }

            currentResults.replaceWith(nextResults);
            currentResults = nextResults;
            const updatedAt = now();
            lastUpdated.textContent = `${formatTime(updatedAt)} UTC`;
            lastUpdated.setAttribute('datetime', updatedAt.toISOString());
            lastUpdated.dataset.refreshState = 'updated';
            refreshStatus.textContent = 'Actualización automática activa.';
            refreshStatus.dataset.refreshState = 'updated';
        } catch {
            if (active) {
                refreshStatus.textContent = 'No se pudo actualizar; se conservan los últimos resultados.';
                refreshStatus.dataset.refreshState = 'error';
                lastUpdated.dataset.refreshState = 'error';
            }
        } finally {
            inFlight = false;
        }
    }

    function pause() {
        if (!active) {
            return;
        }

        active = false;
        clearTimer(timerId);
        timerId = null;
        renderControlState();
    }

    function resume() {
        if (active) {
            return;
        }

        active = true;
        timerId = setTimer(() => refresh(), intervalMs);
        renderControlState();
    }

    renderControlState();
    timerId = setTimer(() => refresh(), intervalMs);
    refreshButton.addEventListener('click', () => {
        if (active) {
            pause();
        } else {
            resume();
        }
    });

    return {
        pause,
        resume,
        refresh,
        isActive: () => active,
        currentResults: () => currentResults,
    };
}
