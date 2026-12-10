<x-layouts.app :title="$detail['application']['display_name'] ?? 'Detalle de aplicación'">
    <div class="mx-auto w-full max-w-7xl space-y-6 p-4 sm:p-6">
        <header class="flex flex-wrap items-start justify-between gap-3 border-b border-ui-divider pb-4">
            <div class="min-w-0">
                <a href="{{ route('oe6.applications.index') }}" class="text-sm text-ui-link hover:underline">← Aplicaciones autorizadas</a>
                @if ($detail)
                    <h1 class="mt-2 break-words text-2xl font-semibold">{{ $detail['application']['display_name'] }}</h1>
                    <p class="mt-1 break-all font-mono text-xs text-ui-muted">{{ $detail['application']['integration_id'] }}</p>
                @else
                    <h1 class="mt-2 text-2xl font-semibold">Detalle de aplicación</h1>
                @endif
            </div>
            @if ($detail)
                @php($applicationStatusLabels = ['active' => 'Activa', 'inactive' => 'Inactiva', 'revoked' => 'Revocada'])
                <x-ui.status as="badge" tone="neutral">{{ $applicationStatusLabels[$detail['application']['status']] ?? 'Desconocida' }}</x-ui.status>
            @endif
        </header>

        @if (! $detail)
            <x-ui.alert tone="error" icon="circle-alert">No están disponibles los resultados de esta aplicación desde el servicio local.</x-ui.alert>
        @else
            <section data-observation-refresh data-refresh-interval-ms="2000"
                     class="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-ui-divider bg-ui-surface p-4"
                     aria-label="Actualización automática de resultados">
                <div>
                    <p class="text-sm font-medium">
                        Última actualización: <time data-observation-last-updated data-refresh-state="updated" aria-live="off"
                                                    datetime="{{ now()->utc()->toIso8601String() }}">{{ now()->utc()->format('H:i:s') }} UTC</time>
                    </p>
                    <p data-observation-refresh-status data-refresh-state="updated" role="status" aria-live="polite"
                       class="text-xs text-ui-muted">Actualización automática activa · cada 2 segundos.</p>
                </div>
                <button type="button" data-observation-refresh-toggle data-testid="observation-refresh-toggle"
                        aria-pressed="true" class="btn btn-secondary btn-sm">
                    Pausar actualización automática
                </button>
            </section>

            <section class="rounded-xl border border-ui-divider bg-ui-surface p-4 sm:p-5" aria-labelledby="period-title">
                <form method="GET" action="{{ route('oe6.applications.detail', $detail['application']['integration_id']) }}"
                      class="flex flex-wrap items-end gap-3">
                    <input type="hidden" name="page" value="{{ $detail['pagination']['page'] }}">
                    <div class="min-w-56 flex-1">
                        <label for="period" class="mb-1 block text-sm font-medium">Periodo de observación</label>
                        <select id="period" name="period" class="select select-bordered w-full" data-testid="observation-period">
                            @foreach ($periodLabels as $value => $label)
                                <option value="{{ $value }}" @selected($selectedPeriod === $value)>{{ $label }}</option>
                            @endforeach
                        </select>
                    </div>
                    <button type="submit" class="btn btn-primary">Aplicar periodo</button>
                    <p id="period-title" class="basis-full text-xs text-ui-muted">
                        Resultados del periodo: {{ $periodLabels[$detail['period']] ?? $detail['period'] }}.
                        Las clasificaciones son predicciones del modelo, no ataques confirmados.
                    </p>
                </form>
            </section>

            <div id="observation-results" data-testid="observation-results" data-period="{{ $detail['period'] }}"
                 data-page="{{ $detail['pagination']['page'] }}">
            <section class="space-y-3" aria-labelledby="summary-title">
                <h2 id="summary-title" class="text-lg font-semibold">Resumen del periodo</h2>
                <div class="grid gap-3 sm:grid-cols-2 xl:grid-cols-5">
                    <x-ui.stat-card label="Solicitudes observadas" :value="number_format($detail['summary']['observations'], 0, ',', ' ')" />
                    <x-ui.stat-card label="Clasificaciones F03 satisfactorias" :value="number_format($detail['summary']['classifications'], 0, ',', ' ')" />
                    <x-ui.stat-card label="Excluidas / no clasificables" :value="number_format($detail['summary']['excluded'], 0, ',', ' ')" />
                    <x-ui.stat-card label="Fallidas" :value="number_format($detail['summary']['errors'], 0, ',', ' ')" />
                    <x-ui.stat-card label="Pendientes" :value="number_format($detail['summary']['pending'], 0, ',', ' ')" />
                </div>
                <p class="text-xs text-ui-muted">Observadas = clasificables admitidas + excluidas persistidas. Fallidas y pendientes son subconjuntos de las admitidas.</p>
            </section>

            <section class="space-y-3" aria-labelledby="representation-title">
                <h2 id="representation-title" class="text-lg font-semibold">Alcance de representación</h2>
                <dl class="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
                    @foreach (['complete' => 'Completa', 'partial' => 'Parcial', 'non_classifiable' => 'No clasificable', 'unknown' => 'No establecido'] as $scope => $label)
                        <x-ui.stat-card :label="$label" :value="number_format($detail['summary']['representation_scopes'][$scope], 0, ',', ' ')" />
                    @endforeach
                </dl>
                @if (count($detail['summary']['exclusion_reasons']) > 0)
                    <div class="rounded-xl border border-ui-divider bg-ui-surface p-4">
                        <h3 class="mb-2 text-sm font-semibold">Motivos de exclusión</h3>
                        <ul class="grid gap-1 text-sm sm:grid-cols-2">
                            @foreach ($detail['summary']['exclusion_reasons'] as $reason => $count)
                                <li class="flex justify-between gap-3"><code class="text-xs">{{ $reason }}</code><span class="tabular-nums">{{ number_format($count, 0, ',', ' ') }}</span></li>
                            @endforeach
                        </ul>
                    </div>
                @endif
            </section>

            <div class="grid min-w-0 gap-5 xl:grid-cols-2">
                <section class="min-w-0 space-y-4 rounded-xl border border-ui-divider bg-ui-surface p-4 sm:p-5" aria-labelledby="prediction-title">
                    <h2 id="prediction-title" class="text-lg font-semibold">Distribución de predicciones</h2>
                    @php($predictionValues = $detail['summary']['predictions'])
                    @php($predictionMax = max(1, ...array_values($predictionValues)))
                    <x-ui.bar-chart title="Clasificaciones satisfactorias" :groups="['Predicciones F03' => $predictionValues]"
                                    :series="['benign' => 'Predicción benigna', 'sqli' => 'Predicción SQLi', 'xss' => 'Predicción XSS']"
                                    :max="$predictionMax" unit="predicciones" unit-singular="predicción" :decimals="0" />
                    <p class="text-xs text-ui-muted">Denominador: clasificaciones con predicción no nula. No representa una tasa de ataques confirmados.</p>
                </section>

                <section class="min-w-0 space-y-4 rounded-xl border border-ui-divider bg-ui-surface p-4 sm:p-5" aria-labelledby="states-title">
                    <h2 id="states-title" class="text-lg font-semibold">Estados de procesamiento</h2>
                    @php($stateLabels = ['queued' => 'En cola', 'processing' => 'Procesando', 'succeeded' => 'Completado', 'inference_failed' => 'Fallo de inferencia', 'invalid_response' => 'Respuesta inválida', 'discarded' => 'Descartado', 'excluded' => 'Excluida'])
                    <dl class="grid grid-cols-2 gap-3 sm:grid-cols-3">
                        @foreach ($stateLabels as $state => $label)
                            <x-ui.stat-card :label="$label" :value="number_format($detail['summary']['states'][$state], 0, ',', ' ')" />
                        @endforeach
                    </dl>
                    @php($errorCodes = array_filter($detail['summary']['error_codes']))
                    @if (count($errorCodes) > 0)
                        <div class="border-t border-ui-divider pt-3">
                            <h3 class="mb-2 text-sm font-semibold">Códigos de error persistidos</h3>
                            <ul class="space-y-1 text-sm">
                                @foreach ($errorCodes as $code => $count)
                                    <li class="flex justify-between gap-3"><code class="text-xs">{{ $code }}</code><span class="tabular-nums">{{ number_format($count, 0, ',', ' ') }}</span></li>
                                @endforeach
                            </ul>
                        </div>
                    @endif
                </section>
            </div>

            <section class="space-y-3" aria-labelledby="latency-title">
                <div>
                    <h2 id="latency-title" class="text-lg font-semibold">Latencias disponibles</h2>
                    <p class="text-xs text-ui-muted">Promedios, extremos y cantidad de valores no nulos del periodo; milisegundos.</p>
                </div>
                @php($latencyLabels = ['inference_ms' => 'Inferencia F03', 'queue_ms' => 'Espera en cola', 'processing_ms' => 'Procesamiento informado por F03', 'worker_ms' => 'Tiempo del worker', 'observation_ms' => 'Demora de observación'])
                <div class="overflow-x-auto rounded-xl border border-ui-divider bg-ui-surface">
                    <table class="w-full text-left text-sm">
                        <caption class="sr-only">Latencias agregadas por métrica para el periodo seleccionado</caption>
                        <thead><tr class="border-b border-ui-divider text-xs text-ui-muted"><th scope="col" class="p-3">Métrica</th><th scope="col" class="p-3">Muestras</th><th scope="col" class="p-3">Media</th><th scope="col" class="p-3">Mínimo</th><th scope="col" class="p-3">Máximo</th></tr></thead>
                        <tbody>
                            @foreach ($latencyLabels as $metric => $label)
                                @php($latency = $detail['summary']['latency_ms'][$metric])
                                <tr class="border-b border-ui-divider last:border-0">
                                    <th scope="row" class="p-3 font-medium">{{ $label }}</th>
                                    <td class="p-3 tabular-nums">{{ number_format($latency['samples'], 0, ',', ' ') }}</td>
                                    <td class="p-3 tabular-nums">{{ $latency['mean_ms'] === null ? '—' : number_format($latency['mean_ms'], 4, ',', ' ') }}</td>
                                    <td class="p-3 tabular-nums">{{ $latency['min_ms'] === null ? '—' : number_format($latency['min_ms'], 4, ',', ' ') }}</td>
                                    <td class="p-3 tabular-nums">{{ $latency['max_ms'] === null ? '—' : number_format($latency['max_ms'], 4, ',', ' ') }}</td>
                                </tr>
                            @endforeach
                        </tbody>
                    </table>
                </div>
            </section>

            <section class="space-y-3" aria-labelledby="history-title">
                <div class="flex flex-wrap items-end justify-between gap-2">
                    <div>
                        <h2 id="history-title" class="text-lg font-semibold">Historial minimizado</h2>
                        <p class="text-xs text-ui-muted">Se muestran estados, predicciones y métricas permitidas. No se almacenan ni presentan solicitudes, URI, cuerpos, cookies o credenciales.</p>
                    </div>
                    <p class="text-xs text-ui-muted">{{ number_format($detail['pagination']['total'], 0, ',', ' ') }} registros · página {{ $detail['pagination']['page'] }}</p>
                </div>
                @if (count($detail['history']) === 0)
                    <p class="rounded-xl border border-ui-divider bg-ui-surface p-4 text-sm text-ui-muted">
                        @if ($detail['pagination']['total'] === 0)
                            No hay observaciones persistidas en el periodo seleccionado.
                        @else
                            Esta página no contiene filas detalladas. Se conservan los agregados del periodo ({{ number_format($detail['summary']['observations'], 0, ',', ' ') }} observaciones); no se reconstruyen eventos a partir de agregados.
                        @endif
                    </p>
                @else
                    <div class="overflow-x-auto rounded-xl border border-ui-divider bg-ui-surface">
                        <table class="w-full min-w-[70rem] text-left text-sm">
                            <caption class="sr-only">Historial minimizado de resultados de observación</caption>
                            <thead><tr class="border-b border-ui-divider text-xs text-ui-muted"><th scope="col" class="p-3">Fecha UTC</th><th scope="col" class="p-3">Estado</th><th scope="col" class="p-3">Representación</th><th scope="col" class="p-3">Predicción</th><th scope="col" class="p-3">Modelo</th><th scope="col" class="p-3">Inferencia ms</th><th scope="col" class="p-3">Cola ms</th><th scope="col" class="p-3">Worker ms</th><th scope="col" class="p-3">Causa / error</th></tr></thead>
                            <tbody>
                                @foreach ($detail['history'] as $record)
                                    <tr class="border-b border-ui-divider last:border-0">
                                        <td class="p-3 tabular-nums">{{ $record['occurred_at'] ?? '—' }}</td>
                                        <td class="p-3">{{ $stateLabels[$record['status']] ?? 'Otro' }}</td>
                                        <td class="p-3">{{ ['complete' => 'Completa', 'partial' => 'Parcial', 'non_classifiable' => 'No clasificable', 'unknown' => 'No establecido'][$record['representation_scope']] ?? 'No establecido' }}</td>
                                        <td class="p-3">{{ $record['prediction'] === null ? '—' : 'Predicción '.$record['prediction'] }}</td>
                                        <td class="p-3">{{ $record['candidate_id'] && $record['bundle_version'] ? $record['candidate_id'].' '.$record['bundle_version'] : '—' }}</td>
                                        <td class="p-3 tabular-nums">{{ $record['inference_ms'] === null ? '—' : number_format($record['inference_ms'], 4, ',', ' ') }}</td>
                                        <td class="p-3 tabular-nums">{{ $record['queue_ms'] === null ? '—' : number_format($record['queue_ms'], 4, ',', ' ') }}</td>
                                        <td class="p-3 tabular-nums">{{ $record['worker_ms'] === null ? '—' : number_format($record['worker_ms'], 4, ',', ' ') }}</td>
                                        <td class="p-3 font-mono text-xs">{{ $record['error_code'] ?? '—' }}</td>
                                    </tr>
                                @endforeach
                            </tbody>
                        </table>
                    </div>
                @endif
                <nav class="flex items-center justify-between" aria-label="Paginación del historial">
                    @if ($detail['pagination']['has_previous'])
                        <a class="btn btn-secondary btn-sm" href="{{ route('oe6.applications.detail', ['integrationId' => $detail['application']['integration_id'], 'period' => $selectedPeriod, 'page' => $detail['pagination']['page'] - 1]) }}">Página anterior</a>
                    @else
                        <span></span>
                    @endif
                    @if ($detail['pagination']['has_next'])
                        <a class="btn btn-secondary btn-sm" href="{{ route('oe6.applications.detail', ['integrationId' => $detail['application']['integration_id'], 'period' => $selectedPeriod, 'page' => $detail['pagination']['page'] + 1]) }}">Página siguiente</a>
                    @endif
                </nav>
            </section>

            </div>
        @endif
    </div>
</x-layouts.app>
