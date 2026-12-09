import test from 'node:test';
import assert from 'node:assert/strict';
import { initializeObservationRefresh } from '../../resources/js/observation-refresh.js';

function makeElement() {
    return {
        textContent: '',
        dataset: {},
        attributes: {},
        listeners: {},
        addEventListener(name, listener) {
            this.listeners[name] = listener;
        },
        setAttribute(name, value) {
            this.attributes[name] = value;
        },
        click() {
            this.listeners.click();
        },
    };
}

function setup(overrides = {}) {
    const timers = [];
    const clearedTimers = [];
    const button = makeElement();
    const lastUpdated = makeElement();
    const refreshStatus = makeElement();
    lastUpdated.textContent = '16:59:00 UTC';
    const results = {
        replacements: [],
        replaceWith(nextResults) {
            this.replacements.push(nextResults);
        },
    };
    const options = {
        refreshButton: button,
        lastUpdated,
        refreshStatus,
        results,
        currentUrl: () => 'http://localhost/aplicaciones/int_example?period=30d&page=2',
        fetchPage: async () => ({ ok: true, text: async () => '<fresh-results>' }),
        parsePage: markup => ({ markup }),
        setTimer: (callback, delay) => {
            const timer = { callback, delay };
            timers.push(timer);
            return timer;
        },
        clearTimer: timer => clearedTimers.push(timer),
        now: () => new Date('2026-12-09T17:00:00Z'),
        formatTime: () => '17:00:00',
        ...overrides,
    };

    return {
        refresh: initializeObservationRefresh(options),
        button,
        lastUpdated,
        refreshStatus,
        results,
        timers,
        clearedTimers,
        options,
    };
}

test('refreshes every two seconds using the current period and page and replaces the results region', async () => {
    const state = setup();

    assert.equal(state.timers.length, 1);
    assert.equal(state.timers[0].delay, 2000);
    assert.equal(state.button.attributes['aria-pressed'], 'true');
    assert.equal(state.button.textContent, 'Pausar actualización automática');
    assert.equal(state.refreshStatus.textContent, 'Actualización automática activa · cada 2 segundos.');

    await state.timers[0].callback();

    assert.equal(state.options.currentUrl(), 'http://localhost/aplicaciones/int_example?period=30d&page=2');
    assert.deepEqual(state.results.replacements, [{ markup: '<fresh-results>' }]);
    assert.equal(state.lastUpdated.textContent, '17:00:00 UTC');
    assert.equal(state.lastUpdated.attributes.datetime, '2026-12-09T17:00:00.000Z');
    assert.equal(state.lastUpdated.dataset.refreshState, 'updated');
    assert.equal(state.refreshStatus.textContent, 'Actualización automática activa.');
});

test('pauses and resumes automatic refresh without changing the selected URL', async () => {
    const fetches = [];
    const state = setup({
        fetchPage: async url => {
            fetches.push(url);
            return { ok: true, text: async () => '<next-results>' };
        },
    });

    state.button.click();
    assert.equal(state.refresh.isActive(), false);
    assert.equal(state.button.attributes['aria-pressed'], 'false');
    assert.equal(state.button.textContent, 'Reanudar actualización automática');
    assert.equal(state.refreshStatus.textContent, 'Actualización automática pausada.');
    assert.deepEqual(state.clearedTimers, [state.timers[0]]);

    await state.timers[0].callback();
    assert.deepEqual(fetches, []);

    state.button.click();
    assert.equal(state.refresh.isActive(), true);
    assert.equal(state.timers[1].delay, 2000);
    await state.timers[1].callback();
    assert.deepEqual(fetches, ['http://localhost/aplicaciones/int_example?period=30d&page=2']);
    assert.equal(state.refreshStatus.textContent, 'Actualización automática activa.');
});

test('keeps the previous results and last successful timestamp when refresh fails', async () => {
    const state = setup({
        fetchPage: async () => ({ ok: false, text: async () => '' }),
    });

    await state.refresh.refresh();

    assert.deepEqual(state.results.replacements, []);
    assert.equal(state.lastUpdated.textContent, '16:59:00 UTC');
    assert.equal(state.lastUpdated.dataset.refreshState, 'error');
    assert.equal(state.refreshStatus.textContent, 'No se pudo actualizar; se conservan los últimos resultados.');
});
