<x-layouts.app title="Laboratorio HTTP">
    <div class="mx-auto w-full max-w-7xl space-y-4 p-4 sm:p-6">
        <header class="flex flex-wrap items-center justify-between gap-3">
            <h1 class="text-2xl font-semibold">Laboratorio HTTP</h1>
            <div class="flex flex-wrap items-center gap-2">
                <x-ui.badge tone="neutral">F03 v1.2</x-ui.badge>
                <x-ui.badge id="engine-status" tone="neutral" role="status">Comprobando disponibilidad…</x-ui.badge>
                <x-ui.button id="refresh-status" variant="secondary" icon="refresh-cw" class="btn-sm">Actualizar</x-ui.button>
            </div>
        </header>

        <div class="grid min-w-0 items-start gap-4 xl:grid-cols-2">
            <x-ui.panel>
                <x-slot:heading><h2>Solicitud HTTP</h2></x-slot:heading>
                <form id="laboratory" class="space-y-4">
                    @csrf
                    <div class="grid gap-3 sm:grid-cols-[9rem_minmax(0,1fr)]">
                        <x-ui.select id="method" name="method" label="Método HTTP">
                            @foreach (['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS'] as $method)
                                <option>{{ $method }}</option>
                            @endforeach
                        </x-ui.select>
                        <div>
                            <x-ui.input id="path" name="path" label="Ruta" value="/productos" required
                                        aria-describedby="path-counter validation-message" class="font-mono" />
                            <p id="path-counter" class="mt-1 text-right text-xs text-ui-muted tabular-nums"></p>
                        </div>
                    </div>

                    @foreach (['query' => 'Query', 'body' => 'Body'] as $field => $label)
                        <fieldset class="space-y-2 border-t border-ui-divider pt-3">
                            <legend class="pr-2 text-sm font-semibold">{{ $label }}</legend>
                            <x-ui.select id="{{ $field }}-state" name="{{ $field }}-state" :label="'Estado de '.$label">
                                <option value="present">Presente</option>
                                <option value="empty">Vacío</option>
                                <option value="absent" selected>Ausente</option>
                                <option value="not_captured">No capturado</option>
                                <option value="redacted">Redactado</option>
                            </x-ui.select>
                            <x-ui.textarea id="{{ $field }}" name="{{ $field }}" :label="'Contenido de '.$label"
                                           disabled aria-describedby="{{ $field }}-counter validation-message"
                                           class="font-mono disabled:bg-ui-canvas" />
                            <p id="{{ $field }}-counter" class="text-right text-xs text-ui-muted tabular-nums"></p>
                        </fieldset>
                    @endforeach

                    <div class="space-y-1 border-t border-ui-divider pt-3">
                        <p id="total-counter" class="text-sm text-ui-muted tabular-nums"></p>
                        <p id="validation-message" class="text-sm text-ui-error" role="alert"></p>
                    </div>

                    <div class="flex flex-wrap gap-2">
                        <x-ui.button type="submit" id="submit">
                            <span id="submit-spinner" hidden class="loading loading-spinner loading-xs motion-reduce:animate-none" aria-hidden="true"></span>
                            <span id="submit-label">Analizar solicitud</span>
                        </x-ui.button>
                        <x-ui.button type="reset" id="reset" variant="secondary">Limpiar</x-ui.button>
                    </div>
                </form>
            </x-ui.panel>

            <x-ui.panel>
                <x-slot:heading class="flex flex-wrap items-center justify-between gap-2">
                    <h2>Resultado</h2>
                    <x-ui.badge id="status" tone="neutral" role="status">Sin analizar</x-ui.badge>
                </x-slot:heading>

                <p id="placeholder" class="rounded-md border border-dashed border-ui-control px-4 py-10 text-center text-sm text-ui-muted">
                    Introduce una solicitud y selecciona Analizar solicitud.
                </p>

                <div id="result" hidden class="space-y-4">
                    <div class="rounded-lg bg-ui-canvas p-4">
                        <p class="text-xs text-ui-muted">Clasificación predicha</p>
                        <p id="prediction" class="mt-1 break-words text-xl font-semibold"></p>
                    </div>
                    <div class="grid grid-cols-1 gap-2 min-[420px]:grid-cols-2">
                        @foreach ([
                            'inference-time' => 'Inferencia ML',
                            'processing-time' => 'Procesamiento ML',
                            'roundtrip-time' => 'Laravel–FastAPI',
                            'browser-time' => 'Tiempo desde navegador',
                        ] as $id => $label)
                            <x-ui.stat-card :label="$label" :value-id="$id" value="" />
                        @endforeach
                    </div>
                    <dl class="border-t border-ui-divider pt-3">
                        <x-ui.data-item label="Modelo utilizado">
                            <x-slot:value><span id="model-version"></span></x-slot:value>
                        </x-ui.data-item>
                    </dl>
                    <p class="text-xs text-ui-muted">Clasificación experimental. No constituye una garantía de seguridad.</p>
                </div>

                <div id="error-panel" hidden>
                    <x-ui.alert tone="error" icon="circle-alert"><span id="error"></span></x-ui.alert>
                </div>
            </x-ui.panel>
        </div>
    </div>

    <script>
        const element = id => document.getElementById(id);

        const form = element('laboratory');
        const submit = element('submit');

        const limits = {
            method: 7,
            path: 5131,
            query: 2120,
            body: 11033
        };

        const encoder = new TextEncoder();
        const size = value =>
            encoder.encode(value ?? '').length;

        let busy = false;
        let revision = 0;

        function invalidateResult() {
            revision++;

            element('result').hidden = true;
            element('placeholder').hidden = false;
            element('error-panel').hidden = true;
            element('error').textContent = '';

            element('status').textContent = busy
                ? 'Solicitud modificada'
                : 'Sin analizar';
        }

        function observation(field) {
            const state = element(field + '-state').value;

            return {
                state,
                raw: state === 'present'
                    ? element(field).value
                    : state === 'empty' ? '' : null
            };
        }

        function predictors() {
            return {
                method: {
                    state: 'present',
                    raw: element('method').value
                },
                path: {
                    state: 'present',
                    raw: element('path').value
                },
                query: observation('query'),
                body: observation('body')
            };
        }

        function validate() {
            const data = predictors();
            let total = 0;
            let message = '';

            for (const field of Object.keys(limits)) {
                const bytes = size(data[field].raw);
                total += bytes;

                if (field !== 'method') {
                    const counter = element(field + '-counter');

                    counter.textContent =
                        `${bytes} / ${limits[field]} bytes`;

                    const invalid = bytes > limits[field] || (data[field].state === 'present' && bytes === 0);
                    counter.classList.toggle('text-ui-error', invalid);
                    counter.classList.toggle('text-ui-muted', !invalid);
                    element(field).setAttribute('aria-invalid', String(invalid));
                }

                if (bytes > limits[field]) {
                    message = `${field}: límite excedido.`;
                }

                if (data[field].state === 'present'
                    && bytes === 0) {
                    message = `${field}: contenido requerido.`;
                }
            }

            if (total > 11077) {
                message = 'Límite total de solicitud excedido.';
            }

            element('total-counter').textContent =
                `Total: ${total} / 11077 bytes`;

            element('validation-message').textContent = message;

            submit.disabled = busy || message !== '';

            return message === '';
        }

        function syncFields() {
            for (const field of ['query', 'body']) {
                const present =
                    element(field + '-state').value === 'present';

                element(field).disabled = !present;
                element(field).required = present;
            }

            validate();
        }

        form.addEventListener('input', () => {
            invalidateResult();
            validate();
        });

        form.addEventListener('change', () => {
            invalidateResult();
            syncFields();
        });

        form.addEventListener('submit', async event => {
            event.preventDefault();

            if (busy || !validate()) return;

            busy = true;
            const submittedRevision = revision;
            submit.disabled = true;

            submit.setAttribute('aria-busy', 'true');
            element('submit-spinner').hidden = false;
            element('submit-label').textContent = 'Analizando…';

            element('status').textContent = 'Procesando';
            element('error-panel').hidden = true;
            element('error').textContent = '';
            element('result').hidden = true;
            element('placeholder').hidden = true;

            const started = performance.now();

            try {
                const response = await fetch(
                    @json(route('laboratory.classify', [], false)),
                    {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'Accept': 'application/json',
                            'X-CSRF-TOKEN':
                                form.querySelector(
                                    '[name="_token"]'
                                ).value
                        },
                        body: JSON.stringify({
                            contract_version: 'oe4.http.v1',
                            predictors: predictors()
                        }),
                        signal: AbortSignal.timeout(8000)
                    }
                );

                const data = await response.json();
                const elapsed = performance.now() - started;

                if (submittedRevision !== revision) {
                    return;
                }

                if (!response.ok) {
                    throw new Error(
                        data.message || 'Error de clasificación.'
                    );
                }

                const labels = {
                    benign: 'Benigno',
                    sqli: 'SQL Injection',
                    xss: 'Cross-Site Scripting'
                };

                if (!Object.hasOwn(labels, data.prediction)) {
                    throw new Error('Respuesta ML inválida.');
                }

                const formatTime = value => {
                    if (!Number.isFinite(value) || value < 0) {
                        throw new Error('Tiempo de respuesta inválido.');
                    }

                    return value.toFixed(4) + ' ms';
                };

                element('prediction').textContent =
                    labels[data.prediction];

                element('prediction').className =
                    'mt-1 break-words text-xl font-semibold ' +
                    (data.prediction === 'benign'
                        ? 'text-ui-success'
                        : 'text-ui-error');

                element('inference-time').textContent =
                    formatTime(data.timing?.inference_ms);

                element('processing-time').textContent =
                    formatTime(data.timing?.processing_ms);

                element('roundtrip-time').textContent =
                    formatTime(data.service_roundtrip_ms);

                element('browser-time').textContent =
                    formatTime(elapsed);

                element('model-version').textContent =
                    `${data.candidate_id} v${data.bundle_version}`;

                element('status').textContent = 'Completado';
                element('result').hidden = false;

            } catch (error) {
                if (submittedRevision !== revision) {
                    return;
                }

                element('status').textContent = 'Error';
                element('error-panel').hidden = false;

                element('error').textContent =
                    error.name === 'TimeoutError'
                        ? 'Tiempo de espera agotado.'
                        : 'No se pudo completar la clasificación.';

            } finally {
                busy = false;
                submit.removeAttribute('aria-busy');
                element('submit-spinner').hidden = true;
                element('submit-label').textContent = 'Analizar solicitud';
                validate();
            }
        });

        form.addEventListener('reset', () => {
            revision++;
            element('result').hidden = true;
            element('placeholder').hidden = false;
            element('error-panel').hidden = true;
            element('error').textContent = '';
            element('status').textContent = 'Sin analizar';

            setTimeout(syncFields, 0);
        });

        async function checkEngineStatus() {
            const indicator = element('engine-status');
            const button = element('refresh-status');

            if (button.disabled) return;

            button.disabled = true;
            indicator.textContent = 'Comprobando...';
            indicator.className = 'badge bg-ui-canvas text-ui-muted';

            try {
                const response = await fetch(
                    @json(route('laboratory.status', [], false)),
                    {
                        cache: 'no-store',
                        signal: AbortSignal.timeout(3000)
                    }
                );

                const data = await response.json();

                if (!response.ok || data.status !== 'ready') {
                    throw new Error('Motor no disponible');
                }

                indicator.textContent = 'Motor disponible';
                indicator.className = 'badge ui-status-success';

            } catch {
                indicator.textContent = 'Motor no disponible';
                indicator.className = 'badge ui-status-error';

            } finally {
                button.disabled = false;
            }
        }

        element('refresh-status')
            .addEventListener('click', checkEngineStatus);

        checkEngineStatus();

        syncFields();
    </script>
</x-layouts.app>
