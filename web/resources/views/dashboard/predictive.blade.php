@php
    $labels = ['benign' => 'Benigno', 'sqli' => 'SQLi', 'xss' => 'XSS', 'abstained' => 'Abstención', 'error' => 'Error'];
    $series = ['precision' => 'Precisión', 'recall' => 'Recall', 'f1' => 'F1'];
    $rates = $predictive['rates'];
    $counts = $predictive['counts'];
    $chart = [];
    foreach ($predictive['rows'] as $class) {
        foreach ($series as $key => $label) {
            $value = $rates[$class.'.'.$key]['value'] ?? null;
            $chart[$labels[$class]][$key] = $value === null ? null : (float) $value * 100;
        }
    }
    $support = array_column($predictive['classes'], 'support');
    $attackCases = $predictive['classes']['sqli']['support'] + $predictive['classes']['xss']['support'];
    $benignCases = $predictive['classes']['benign']['support'];
@endphp

<section class="min-w-0 space-y-3" aria-labelledby="predictive-title">
    <header>
        <h2 id="predictive-title" class="text-lg font-semibold">Validación interna · FI07 / DS05</h2>
        <p class="text-sm text-ui-muted">Corte {{ $predictive['source']['date_utc'] }} UTC · Protocolo P4</p>
    </header>

    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(100%,12rem),1fr))] gap-3">
        <x-ui.stat-card label="Macro-F1" :value="$percent($rates['macro_f1']['value'])" />
        <x-ui.stat-card label="Casos clasificados · Cobertura" :value="$number($counts['classified']).' · '.$percent($rates['coverage']['value'], 0)" />
        <x-ui.stat-card :label="'Omisiones estrictas · '.$number($counts['missed_strict']).'/'.$number($attackCases)" :value="$percent($rates['omission_strict']['value'], 4)" />
        <x-ui.stat-card :label="'Falsas alarmas · '.$number($counts['false_alarms']).'/'.$number($benignCases)" :value="$percent($rates['far']['value'], 4)" />
    </div>

    <div class="grid min-w-0 gap-3 xl:grid-cols-[2fr_1fr]">
        <x-ui.panel>
            <x-slot:heading><h3>Rendimiento por clase</h3></x-slot:heading>
            <x-ui.bar-chart title="Precisión, recall y F1" :groups="$chart" :series="$series" :max="100" unit="%" />
            <x-ui.table-scroll label="Métricas por clase e intervalos de confianza" class="mt-4">
                <thead><tr><th scope="col">Clase</th><th scope="col">Soporte real</th><th scope="col">Predichos</th>
                    @foreach ($series as $label)
                        <th scope="col">{{ $label }} · IC95 %</th>
                    @endforeach
                </tr></thead>
                <tbody>
                    @foreach ($predictive['rows'] as $class)
                        <tr>
                            <th scope="row">{{ $labels[$class] }}</th>
                            <td>{{ $number($predictive['classes'][$class]['support']) }}</td>
                            <td>{{ $number($predictive['classes'][$class]['predicted']) }}</td>
                            @foreach ($series as $key => $label)
                                @php($metric = $rates[$class.'.'.$key])
                                <td>
                                    <span class="block font-medium">{{ $percent($metric['value']) }}</span>
                                    <span class="whitespace-nowrap text-xs text-ui-muted">{{ $percent($metric['ci95'][0]) }} – {{ $percent($metric['ci95'][1]) }}</span>
                                </td>
                            @endforeach
                        </tr>
                    @endforeach
                </tbody>
            </x-ui.table-scroll>
            <p class="mt-2 text-xs text-ui-muted">Precisión: predichos de la clase. Recall: soporte real. F1: media armónica de precisión y recall.</p>
        </x-ui.panel>

        <x-ui.panel>
            <x-slot:heading><h3>Modelo de referencia</h3></x-slot:heading>
            <dl class="grid grid-cols-2 gap-3">
                <x-ui.data-item label="Paquete" :value="$model['candidate_id'].' v'.$model['bundle_version']" />
                <x-ui.data-item label="Representación" :value="$model['representation_id']" />
                <x-ui.data-item label="Modelo" :value="$model['model_id'].' · C='.$number($model['regularization_c'])" />
                <x-ui.data-item label="Entrenamiento" :value="$model['dataset_role']" />
                <x-ui.data-item label="Características" :value="$number($model['n_features'])" />
                <x-ui.data-item label="Contrato" :value="$model['contract_version']" />
            </dl>
            <p class="mt-4 break-words text-xs text-ui-muted">Fuente: {{ $model['source']['path'] }}</p>
            <p class="mt-2 text-xs text-ui-muted">DS05 corresponde a validación interna. La evaluación externa queda pendiente.</p>
            <x-ui.alert tone="warning" class="mt-3">
                Registro de ejecución única: {{ $predictive['execution_lock']['value'] ?? 'pendiente de cotejo' }}.
            </x-ui.alert>
        </x-ui.panel>
    </div>

    <x-ui.panel>
        <x-slot:heading><h3>Matriz de confusión</h3></x-slot:heading>
        <x-ui.table-scroll label="Matriz de confusión, real por predicho">
            <thead><tr><th scope="col">Real / predicho</th>
                @foreach ($predictive['columns'] as $class)
                    <th scope="col">{{ $labels[$class] }}</th>
                @endforeach
                <th scope="col">Soporte</th></tr></thead>
            <tbody>
                @foreach ($predictive['rows'] as $i => $class)
                    <tr>
                        <th scope="row">{{ $labels[$class] }}</th>
                        @foreach ($predictive['matrix'][$i] as $j => $cell)
                            <td @class(['bg-ui-info-surface font-semibold' => $i === $j])>{{ $number($cell) }}</td>
                        @endforeach
                        <td>{{ $number($support[$i]) }}</td>
                    </tr>
                @endforeach
            </tbody>
            <tfoot><tr><th scope="row">Total</th>
                @foreach ($predictive['columns'] as $j => $class)
                    <td>{{ $number(array_sum(array_column($predictive['matrix'], $j))) }}</td>
                @endforeach
                <td>{{ $number($counts['total']) }}</td>
            </tr></tfoot>
        </x-ui.table-scroll>

        <details class="mt-4 border-t border-ui-divider pt-3">
            <summary class="cursor-pointer text-sm font-semibold">Indicadores globales e intervalos de confianza</summary>
            <x-ui.table-scroll label="Indicadores globales" class="mt-3">
                <thead><tr><th scope="col">Indicador</th><th scope="col">Estimación</th><th scope="col">IC95 %</th><th scope="col">Denominador o base</th></tr></thead>
                <tbody>
                    @foreach ([
                        'accuracy' => ['Exactitud', $number($counts['correct']).'/'.$number($counts['total'])],
                        'macro_f1' => ['Macro-F1', 'Media de las tres clases'],
                        'macro_precision' => ['Precisión macro', 'Media de las tres clases'],
                        'macro_recall' => ['Recall macro', 'Media de las tres clases'],
                        'weighted_f1' => ['F1 ponderado', 'Ponderado por soporte de clase'],
                        'balanced_accuracy' => ['Exactitud balanceada', 'Recall medio por clase'],
                        'coverage' => ['Cobertura', $number($counts['classified']).'/'.$number($counts['total'])],
                        'omission_strict' => ['Omisión estricta', $number($counts['missed_strict']).'/'.$number($attackCases)],
                        'omission_effective' => ['Omisión efectiva', $number($counts['missed_effective']).'/'.$number($attackCases)],
                        'far' => ['Falsas alarmas', $number($counts['false_alarms']).'/'.$number($benignCases)],
                        'abstention_rate' => ['Abstención', $number($counts['abstentions']).'/'.$number($counts['total'])],
                        'error_rate' => ['Error', $number($counts['errors']).'/'.$number($counts['total'])],
                    ] as $key => [$label, $basis])
                        <tr><th scope="row">{{ $label }}</th><td>{{ $percent($rates[$key]['value'], 4) }}</td>
                            <td class="whitespace-nowrap">{{ $percent($rates[$key]['ci95'][0], 4) }} – {{ $percent($rates[$key]['ci95'][1], 4) }}</td><td>{{ $basis }}</td></tr>
                    @endforeach
                </tbody>
            </x-ui.table-scroll>
            <p class="mt-2 text-xs text-ui-muted">Intervalos con {{ $number($rates['macro_f1']['replicates']) }} réplicas válidas.</p>
        </details>
        <p class="mt-3 break-words text-xs text-ui-muted">
            <a class="text-ui-link underline" href="{{ $predictive['source']['url'] }}">OE5 V0.4</a>
            · {{ $predictive['source']['experiment_id'] }}
        </p>
    </x-ui.panel>
</section>
