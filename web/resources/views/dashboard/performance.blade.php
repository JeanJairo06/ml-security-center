@php
    $benchmarkMetrics = [
        'requests' => ['Solicitudes', 0],
        'successful' => ['Éxitos', 0],
        'errors' => ['Errores', 0],
        'median_ms' => ['p50 (ms)', 2],
        'p95_ms' => ['p95 (ms)', 2],
        'p99_ms' => ['p99 (ms)', 2],
        'throughput_rps' => ['Solicitudes/s', 2],
    ];
    $charts = ['p95_ms' => [], 'throughput_rps' => []];
    foreach ($benchmark['scenarios'] as $scenario => $details) {
        foreach ($details['levels'] as $level => $values) {
            foreach (array_keys($charts) as $metric) {
                $charts[$metric]['Concurrencia '.$level][$scenario] = $values[$metric];
            }
        }
    }
    $axisLimits = [];
    foreach (['p95_ms' => 10, 'throughput_rps' => 50] as $metric => $step) {
        $values = array_merge([], ...array_values(array_map('array_values', $charts[$metric])));
        $axisLimits[$metric] = max($step, (int) ceil(max($values ?: [0]) / $step) * $step);
    }
    $fi06Metrics = [
        'pipeline_mean' => 'Pipeline media (ms/lote)',
        'pipeline_p50' => 'Pipeline p50 (ms/lote)',
        'pipeline_p95' => 'Pipeline p95 (ms/lote)',
        'prediction_p50' => 'Predicción p50 (ms/lote)',
        'prediction_p95' => 'Predicción p95 (ms/lote)',
        'throughput' => 'Solicitudes/s',
        'peak_rss' => 'RSS pico (MiB)',
    ];
@endphp

<section class="min-w-0 space-y-3" aria-labelledby="benchmark-title">
    <header>
        <h2 id="benchmark-title" class="text-lg font-semibold">Rendimiento histórico · {{ $benchmark['source']['experiment_id'] }}</h2>
        <p class="text-sm text-ui-muted">{{ $benchmark['source']['scope'] }} · {{ $benchmark['source']['date_lima'] }} (Lima)</p>
    </header>
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(100%,12rem),1fr))] gap-3">
        <x-ui.stat-card label="Ventanas" :value="$number($benchmark['windows'])" />
        <x-ui.stat-card label="Solicitudes del ensayo" :value="$number($benchmark['total_requests'])" />
        <x-ui.stat-card label="Errores del ensayo" :value="$number($benchmark['total_errors'])" />
        <x-ui.stat-card label="Resultado del ensayo" :value="$benchmark['status']" />
    </div>

    <x-ui.panel>
        <x-slot:heading><h3>Comparación por concurrencia</h3></x-slot:heading>
        <p class="mb-3 text-sm text-ui-muted">
            E1: {{ $benchmark['scenarios']['E1']['route'] }} · E2: {{ $benchmark['scenarios']['E2']['route'] }}.
            {{ $number($benchmark['repetitions_per_level']) }} repeticiones por nivel y escenario.
        </p>
        <div class="grid gap-6 lg:grid-cols-2">
            <x-ui.bar-chart title="Latencia p95" :groups="$charts['p95_ms']" :series="['E1' => 'E1', 'E2' => 'E2']"
                            :max="$axisLimits['p95_ms']" unit="ms" />
            <x-ui.bar-chart title="Throughput" :groups="$charts['throughput_rps']" :series="['E1' => 'E1', 'E2' => 'E2']"
                            :max="$axisLimits['throughput_rps']" unit="sol/s" />
        </div>
        <x-ui.table-scroll label="Resultados por escenario y concurrencia" class="mt-4">
            <thead><tr><th scope="col">Escenario</th><th scope="col">Concurrencia</th>
                @foreach ($benchmarkMetrics as [$label, $decimals])
                    <th scope="col" class="whitespace-nowrap">{{ $label }}</th>
                @endforeach
            </tr></thead>
            <tbody>
                @foreach ($benchmark['scenarios'] as $scenario => $details)
                    @foreach ($details['levels'] as $level => $values)
                        <tr><th scope="row">{{ $scenario }}</th><td>{{ $level }}</td>
                            @foreach ($benchmarkMetrics as $key => [$label, $decimals])
                                <td class="whitespace-nowrap">{{ $number($values[$key] ?? null, $decimals) }}</td>
                            @endforeach
                        </tr>
                    @endforeach
                @endforeach
            </tbody>
        </x-ui.table-scroll>
        <p class="mt-3 break-words text-xs text-ui-muted">Fuente consolidada: {{ $benchmark['source']['path'] }}</p>
    </x-ui.panel>
</section>

<section class="min-w-0 space-y-3" aria-labelledby="fi06-title">
    <header>
        <h2 id="fi06-title" class="text-lg font-semibold">Rendimiento histórico · FI06</h2>
        <p class="text-sm text-ui-muted">{{ $fi06['source']['scope'] }} · {{ $fi06['source']['date_utc'] }} UTC</p>
    </header>
    <x-ui.panel>
        <x-slot:heading><h3>Benchmark local por plataforma y lote</h3></x-slot:heading>
        <x-ui.table-scroll label="Resultados FI06 por plataforma y lote">
            <thead><tr><th scope="col">Plataforma / lote</th><th scope="col">Hilos</th>
                @foreach ($fi06Metrics as $label)
                    <th scope="col">{{ $label }}</th>
                @endforeach
            </tr></thead>
            <tbody>
                @foreach ($fi06['scenarios'] as $scenario)
                    <tr>
                        <th scope="row" class="whitespace-nowrap">{{ $scenario['platform'] }} · N={{ $number($scenario['batch_size']) }}</th>
                        <td>{{ $number($scenario['threads']) }}</td>
                        @foreach ($fi06Metrics as $key => $label)
                            <td class="whitespace-nowrap">{{ $number($scenario['metrics'][$key] ?? null, $key === 'throughput' ? 2 : 4) }}</td>
                        @endforeach
                    </tr>
                @endforeach
            </tbody>
        </x-ui.table-scroll>
        <p class="mt-3 text-xs text-ui-muted">La predicción exclusiva usa una matriz prevectorizada. Los tiempos por lote y los tiempos HTTP por solicitud corresponden a ensayos distintos. FI06 no publica intervalos para estas filas.</p>
        <details class="mt-2 text-xs">
            <summary class="cursor-pointer font-medium">Fuente e identificadores de FI06</summary>
            <p class="mt-2"><a class="text-ui-link underline" href="{{ $fi06['source']['url'] }}">OE5 V0.4 · 03_Resultados</a></p>
            <ul class="mt-1 space-y-1 break-words text-ui-muted">
                @foreach (array_unique(array_column($fi06['scenarios'], 'id')) as $id)
                    <li>{{ $id }}</li>
                @endforeach
            </ul>
        </details>
    </x-ui.panel>
</section>
