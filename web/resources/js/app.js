import { Alpine, Livewire } from '../../vendor/livewire/livewire/dist/livewire.esm';
import appNavigation from './app-navigation';
import engineAvailability from './engine-availability';
import { initializeObservationRefresh } from './observation-refresh';

Alpine.data('appNavigation', appNavigation);
Alpine.data('engineAvailability', engineAvailability);

Livewire.start();

const observationRefreshRoot = document.querySelector('[data-observation-refresh]');

if (observationRefreshRoot) {
    const refreshButton = observationRefreshRoot.querySelector('[data-observation-refresh-toggle]');
    const lastUpdated = observationRefreshRoot.querySelector('[data-observation-last-updated]');
    const refreshStatus = observationRefreshRoot.querySelector('[data-observation-refresh-status]');
    const results = document.querySelector('#observation-results');

    if (refreshButton && lastUpdated && refreshStatus && results) {
        initializeObservationRefresh({
            refreshButton,
            lastUpdated,
            refreshStatus,
            results,
            currentUrl: () => window.location.href,
            fetchPage: url => window.fetch(url, {
                method: 'GET',
                credentials: 'same-origin',
                cache: 'no-store',
                headers: {
                    Accept: 'text/html',
                    'X-Requested-With': 'XMLHttpRequest',
                },
            }),
            parsePage: markup => new DOMParser()
                .parseFromString(markup, 'text/html')
                .querySelector('#observation-results'),
            intervalMs: Number(observationRefreshRoot.dataset.refreshIntervalMs) || 2000,
        });
    }
}
