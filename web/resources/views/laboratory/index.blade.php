<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1.0">

    <title>Laboratorio HTTP | ML Security Center</title>

    @vite(['resources/css/app.css', 'resources/js/app.js'])
</head>

<body class="bg-slate-950 text-slate-100 min-h-screen">

    <header class="border-b border-slate-800 px-8 py-5">
        <h1 class="text-xl font-semibold">
            ML Security Center
        </h1>
        <p class="text-sm text-slate-400">
            HTTP Threat Detection
        </p>
    </header>

    <main class="max-w-5xl mx-auto p-8 space-y-6">

        <div>
            <h2 class="text-3xl font-bold">
                Laboratorio HTTP
            </h2>
            <p class="text-slate-400 mt-2">
                Clasificación mediante el modelo F03.
                Utiliza datos sintéticos de prueba.
            </p>
        </div>

        <form id="laboratory"
              class="bg-slate-900 border border-slate-800
                     rounded-xl p-6 space-y-5">

            @csrf

            <div>
                <label for="method">Método HTTP</label>

                <select id="method"
                        class="w-full bg-slate-800 rounded-lg p-3 mt-2">
                    @foreach (['GET', 'POST', 'PUT', 'PATCH',
                               'DELETE', 'HEAD', 'OPTIONS'] as $method)
                        <option>{{ $method }}</option>
                    @endforeach
                </select>
            </div>

            <div>
                <label for="path">Path</label>

                <input id="path"
                       value="/productos"
                       required
                       class="w-full bg-slate-800 rounded-lg p-3 mt-2">
            </div>

            @foreach (['query' => 'Query', 'body' => 'Body']
                       as $field => $label)

                <div class="space-y-2">
                    <label for="{{ $field }}">{{ $label }}</label>

                    <select id="{{ $field }}-state"
                            class="w-full bg-slate-800 rounded-lg p-3">
                        <option value="present">Presente</option>
                        <option value="empty">Vacío</option>
                        <option value="absent" selected>Ausente</option>
                        <option value="not_captured">No capturado</option>
                        <option value="redacted">Redactado</option>
                    </select>

                    <textarea id="{{ $field }}"
                              rows="3"
                              disabled
                              class="w-full bg-slate-800 rounded-lg p-3
                                     disabled:opacity-50"></textarea>
                </div>

            @endforeach

            <div class="flex gap-3">
                <button type="submit"
                        id="submit"
                        class="bg-blue-600 rounded-lg px-6 py-3
                               font-semibold disabled:opacity-50">
                    Analizar solicitud
                </button>

                <button type="reset"
                        class="border border-slate-700 rounded-lg
                               px-6 py-3">
                    Limpiar
                </button>
            </div>
        </form>

        <section id="result"
                 class="bg-slate-900 border border-slate-800
                        rounded-xl p-6 space-y-4"
                 hidden>

            <p class="text-slate-400">
                Resultado de clasificación
            </p>

            <h3 id="prediction"
                class="text-3xl font-bold"></h3>

            <div class="grid grid-cols-2 gap-6">

                <div>
                    <p class="text-slate-400">Inferencia ML</p>
                    <p id="inference-time" class="text-xl"></p>
                </div>

                <div>
                    <p class="text-slate-400">Procesamiento ML</p>
                    <p id="processing-time" class="text-xl"></p>
                </div>

                <div>
                    <p class="text-slate-400">Comunicación con ML</p>
                    <p id="roundtrip-time" class="text-xl"></p>
                </div>

                <div>
                    <p class="text-slate-400">Modelo</p>
                    <p id="model-version" class="text-xl"></p>
                </div>

            </div>
        </section>

        <p id="error" role="alert" class="text-red-400"></p>

    </main>

    <script>
        const form = document.getElementById('laboratory');
        const result = document.getElementById('result');
        const error = document.getElementById('error');
        const submit = document.getElementById('submit');

        const element = id => document.getElementById(id);

        function syncFields() {
            for (const field of ['query', 'body']) {
                const present =
                    element(field + '-state').value === 'present';

                element(field).disabled = !present;
                element(field).required = present;
            }
        }

        for (const field of ['query', 'body']) {
            element(field + '-state')
                .addEventListener('change', syncFields);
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

        form.addEventListener('submit', async event => {
            event.preventDefault();

            submit.disabled = true;
            error.textContent = '';
            result.hidden = true;

            const payload = {
                contract_version: 'oe4.http.v1',
                predictors: {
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
                }
            };

            try {
                const response = await fetch(
                    @json(route('laboratory.classify')),
                    {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'Accept': 'application/json',
                            'X-CSRF-TOKEN':
                                form.querySelector('[name="_token"]').value
                        },
                        body: JSON.stringify(payload)
                    }
                );

                const data = await response.json();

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

                element('prediction').textContent =
                    labels[data.prediction];

                element('prediction').className =
                    'text-3xl font-bold ' +
                    (data.prediction === 'benign'
                        ? 'text-emerald-400'
                        : 'text-red-400');

                element('inference-time').textContent =
                    data.timing.inference_ms + ' ms';

                element('processing-time').textContent =
                    data.timing.processing_ms + ' ms';

                element('roundtrip-time').textContent =
                    data.service_roundtrip_ms + ' ms';

                element('model-version').textContent =
                    data.candidate_id + ' v' + data.bundle_version;

                result.hidden = false;

            } catch (exception) {
                error.textContent = exception.message;
            } finally {
                submit.disabled = false;
            }
        });

        form.addEventListener('reset', () => {
            result.hidden = true;
            error.textContent = '';
            setTimeout(syncFields, 0);
        });

        syncFields();
    </script>

</body>
</html>
