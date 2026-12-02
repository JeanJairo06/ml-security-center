const states = {
    checking: { label: 'Comprobando disponibilidad…', icon: 'refresh-cw', tone: 'bg-ui-canvas text-ui-muted' },
    ready: { label: 'Motor disponible', icon: 'circle-check', tone: 'ui-status-success' },
    unavailable: { label: 'Motor no disponible', icon: 'triangle-alert', tone: 'ui-status-warning' },
    error: { label: 'Error de comunicación', icon: 'circle-alert', tone: 'ui-status-error' },
};

const limaTime = new Intl.DateTimeFormat('es-PE', {
    timeZone: 'America/Lima',
    dateStyle: 'short',
    timeStyle: 'medium',
});

export default function engineAvailability() {
    return {
        state: 'checking',
        pending: false,
        completedAt: null,

        get presentation() {
            return states[this.state];
        },

        get completedLabel() {
            return this.completedAt ? limaTime.format(this.completedAt) : '';
        },

        init() {
            this.check();
        },

        async check() {
            if (this.pending) {
                return;
            }

            this.pending = true;
            this.state = 'checking';

            try {
                const response = await fetch(this.$root.dataset.statusUrl, {
                    headers: { Accept: 'application/json' },
                    cache: 'no-store',
                    signal: AbortSignal.timeout(3000),
                });
                const body = await response.json();

                if (response.status === 200 && body?.status === 'ready') {
                    this.state = 'ready';
                } else if (response.status === 503 && body?.status === 'unavailable') {
                    this.state = 'unavailable';
                } else {
                    this.state = 'error';
                }
            } catch {
                this.state = 'error';
            } finally {
                this.completedAt = new Date();
                this.pending = false;
            }
        },
    };
}
