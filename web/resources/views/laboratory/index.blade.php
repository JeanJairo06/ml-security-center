
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1.0">
    <title>Laboratorio HTTP | ML Security Center</title>

    @fonts
    @vite(['resources/css/app.css', 'resources/js/app.js'])
</head>

<body class="min-h-screen bg-slate-950 text-slate-100">

    <header class="border-b border-slate-800 bg-slate-900">
        <div class="max-w-7xl mx-auto px-6 py-5 flex
                    items-center justify-between">
            <div>
                <h1 class="text-xl font-bold">
                    ML Security Center
                </h1>
                <p class="text-sm text-slate-400">
                    HTTP Threat Detection
                </p>
            </div>

            <div class="flex items-center gap-4">

                <span id="engine-status"
                      role="status"
                      class="text-sm text-slate-400">
                    Comprobando disponibilidad...
                </span>

                <button type="button"
                        id="refresh-status"
                        class="text-sm border border-slate-700
                               rounded-lg px-3 py-2">
                    Actualizar
                </button>

                <span class="rounded-full bg-slate-800
                         px-4 py-2 text-sm">
                    F03 v1.2
                </span>

            </div>
        </div>
    </header>

    <main class="max-w-7xl mx-auto px-6 py-8 space-y-6">

        <div>
            <h2 class="text-3xl font-bold">
                Laboratorio HTTP
            </h2>
            <p class="mt-2 text-slate-400">
                Clasifica solicitudes sintéticas utilizando
                el modelo definitivo.
            </p>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-2
                    gap-6 items-start">

            <form id="laboratory"
                  class="bg-slate-900 rounded-xl
                         border border-slate-800 p-6 space-y-5">

                @csrf

                <h3 class="text-lg font-semibold">
                    Solicitud HTTP
                </h3>

                <div>
                    <label for="method">Método HTTP</label>
                    <select id="method"
                            class="w-full bg-slate-800
                                   rounded-lg p-3 mt-2">
                        @foreach (['GET', 'POST', 'PUT',
                                   'PATCH', 'DELETE', 'HEAD',
                                   'OPTIONS'] as $method)
                            <option>{{ $method }}</option>
                        @endforeach
                    </select>
                </div>

                <div>
                    <label for="path">Path</label>
                    <input id="path"
                           value="/productos"
                           required
                           class="w-full bg-slate-800
                                  rounded-lg p-3 mt-2">

                    <p id="path-counter"
                       class="text-xs text-right
                              text-slate-400 mt-1"></p>
                </div>

                @foreach (['query' => 'Query', 'body' => 'Body']
                           as $field => $label)

                    <div class="space-y-2">
                        <label for="{{ $field }}">
                            {{ $label }}
                        </label>

                        <select id="{{ $field }}-state"
                                class="w-full bg-slate-800
                                       rounded-lg p-3">
                            <option value="present">
                                Presente
                            </option>
                            <option value="empty">
                                Vacío
                            </option>
                            <option value="absent" selected>
                                Ausente
                            </option>
                            <option value="not_captured">
                                No capturado
                            </option>
                            <option value="redacted">
                                Redactado
                            </option>
                        </select>

                        <textarea id="{{ $field }}"
                                  rows="3"
                                  disabled
                                  class="w-full bg-slate-800
                                         rounded-lg p-3
                                         disabled:opacity-50"></textarea>

                        <p id="{{ $field }}-counter"
                           class="text-xs text-right
                                  text-slate-400"></p>
                    </div>

                @endforeach

                <div class="border-t border-slate-800 pt-4">
                    <p id="total-counter"
                       class="text-sm text-slate-400"></p>

                    <p id="validation-message"
                       class="text-sm text-red-400 mt-2"
                       role="alert"></p>
                </div>

                <div class="flex gap-3">
                    <button type="submit"
                            id="submit"
                            class="flex-1 bg-blue-600
                                   hover:bg-blue-500 rounded-lg
                                   px-5 py-3 font-semibold
                                   disabled:opacity-50">
                        Analizar solicitud
                    </button>

                    <button type="reset"
                            id="reset"
                            class="border border-slate-700
                                   rounded-lg px-5 py-3
                                   disabled:opacity-50">
                        Limpiar
                    </button>
                </div>

            </form>

            <section class="bg-slate-900 rounded-xl
                            border border-slate-800
                            p-6 space-y-5">

                <div class="flex justify-between items-center">
                    <h3 class="text-lg font-semibold">
                        Resultado
                    </h3>

                    <span id="status"
                          class="text-sm text-slate-400">
                        Sin analizar
                    </span>
                </div>

                <div id="placeholder"
                     class="py-20 text-center text-slate-400">
                    Introduce una solicitud y selecciona
                    Analizar solicitud.
                </div>

                <div id="result" hidden
                     aria-live="polite"
                     class="space-y-5">

                    <div class="bg-slate-800 rounded-lg p-5">
                        <p class="text-sm text-slate-400">
                            Clase predicha
                        </p>

                        <h4 id="prediction"
                            class="text-3xl font-bold mt-2"></h4>
                    </div>

                    <div class="grid grid-cols-2 gap-4">

                        @foreach ([
                            'inference-time' => 'Inferencia ML',
                            'processing-time' => 'Procesamiento ML',
                            'roundtrip-time' => 'Laravel–FastAPI',
                            'browser-time' => 'Tiempo desde navegador'
                        ] as $id => $label)

                            <div class="bg-slate-800
                                        rounded-lg p-4">
                                <p class="text-sm text-slate-400">
                                    {{ $label }}
                                </p>

                                <p id="{{ $id }}"
                                   class="text-xl font-semibold
                                          mt-2"></p>
                            </div>

                        @endforeach

                    </div>

                    <div class="border-t border-slate-800 pt-4">
                        <p class="text-sm text-slate-400">
                            Modelo utilizado
                        </p>

                        <p id="model-version"
                           class="font-semibold mt-1"></p>
                    </div>

                    <p class="text-xs text-slate-500">
                        Clasificación experimental.
                        No constituye una garantía de seguridad.
                    </p>
                </div>

                <p id="error" role="alert"
                   class="text-red-400 text-sm"></p>

            </section>
        </div>
    </main>

    <script>
        const element = id => document.getElementById(id);

        const form = element('laboratory');
        const submit = element('submit');
        const reset = element('reset');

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

                    counter.classList.toggle(
                        'text-red-400',
                        bytes > limits[field]
                    );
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
        async function checkEngineStatus() {
            const indicator = element('engine-status');
            const button = element('refresh-status');

            button.disabled = true;
            indicator.textContent = 'Comprobando...';
            indicator.className = 'text-sm text-slate-400';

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
                indicator.className = 'text-sm text-emerald-400';

            } catch {
                indicator.textContent = 'Motor no disponible';
                indicator.className = 'text-sm text-red-400';

            } finally {
                button.disabled = false;
            }
        }

        element('refresh-status')
            .addEventListener('click', checkEngineStatus);

        checkEngineStatus();

        syncFields();
        });

        form.addEventListener('submit', async event => {
            event.preventDefault();

            if (busy || !validate()) return;

            busy = true;
            const submittedRevision = revision;
            submit.disabled = true;
            reset.disabled = true;

            submit.textContent = 'Analizando...';

            element('status').textContent = 'Procesando';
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
                    'text-3xl font-bold mt-2 ' +
                    (data.prediction === 'benign'
                        ? 'text-emerald-400'
                        : 'text-red-400');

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

                element('error').textContent =
                    error.name === 'TimeoutError'
                        ? 'Tiempo de espera agotado.'
                        : 'No se pudo completar la clasificación.';

            } finally {
                busy = false;
                reset.disabled = false;
                submit.textContent = 'Analizar solicitud';
                validate();
            }
        });

        form.addEventListener('reset', () => {
            revision++;
            element('result').hidden = true;
            element('placeholder').hidden = false;
            element('error').textContent = '';
            element('status').textContent = 'Sin analizar';

            setTimeout(syncFields, 0);
        });

        async function checkEngineStatus() {
            const indicator = element('engine-status');
            const button = element('refresh-status');

            button.disabled = true;
            indicator.textContent = 'Comprobando...';
            indicator.className = 'text-sm text-slate-400';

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
                indicator.className = 'text-sm text-emerald-400';

            } catch {
                indicator.textContent = 'Motor no disponible';
                indicator.className = 'text-sm text-red-400';

            } finally {
                button.disabled = false;
            }
        }

        element('refresh-status')
            .addEventListener('click', checkEngineStatus);

        checkEngineStatus();

        syncFields();
    </script>
</body>
</html>
