<x-layouts.app title="Modelo">
    <div class="mx-auto w-full max-w-7xl space-y-6 p-4 sm:p-6">
        <header class="flex flex-wrap items-center justify-between gap-3 border-b border-ui-divider pb-4">
            <div class="flex flex-wrap items-center gap-3">
                <h1 class="text-2xl font-semibold">
                    Modelo{{ $dashboard ? ' '.$dashboard['model']['candidate_id'].' v'.$dashboard['model']['bundle_version'] : '' }}
                </h1>
                @if ($dashboard)
                    <x-ui.badge tone="neutral" icon="info">Congelado</x-ui.badge>
                @endif
            </div>
            <a href="{{ url('/') }}" class="btn btn-outline btn-sm">Volver a Inicio</a>
        </header>

        @if ($dashboard)
            @php
                $model = $dashboard['model'];
                $predictive = $dashboard['predictive'];
                $modelPage = true;
            @endphp

            <div class="grid min-w-0 gap-3 lg:grid-cols-2">
                @include('dashboard.model-details')
                <x-ui.panel>
                    <x-slot:heading><h2>Arquitectura y entrenamiento</h2></x-slot:heading>
                    <ol class="grid gap-2 text-sm">
                        <li class="rounded-md bg-ui-canvas p-2">Captura HTTP estructurada</li>
                        <li class="rounded-md bg-ui-canvas p-2">{{ $model['representation_id'] }} · Trigramas de caracteres de ruta, consulta y cuerpo</li>
                        <li class="rounded-md bg-ui-canvas p-2">{{ $model['model_id'] }} · Clasificador lineal LinearSVC</li>
                        <li class="rounded-md bg-ui-canvas p-2">Salida · Clase predicha</li>
                    </ol>
                    <p class="mt-3 text-sm text-ui-muted">
                        {{ $model['dataset_role'] }} es el conjunto de entrenamiento. El método HTTP pertenece al contrato de captura.
                        El clasificador produce márgenes; la ficha muestra métricas agregadas de evaluación.
                    </p>
                </x-ui.panel>
            </div>

            @include('dashboard.predictive')

            <x-ui.panel>
                <x-slot:heading><h2>Procedencia y alcance</h2></x-slot:heading>
                <p class="mb-3 text-sm text-ui-muted">
                    Evaluación interna según el protocolo P4. La generalización externa sigue sin acreditarse.
                    La trazabilidad usa los agregados verificados del snapshot y los metadatos del paquete congelado.
                </p>
                <dl class="grid min-w-0 gap-3 md:grid-cols-2">
                    <x-ui.data-item label="Hojas de evaluación" :value="implode(', ', $predictive['source']['sheets'])" />
                    <x-ui.data-item label="Esquema del snapshot" :value="$dashboard['schema_version']" />
                    <x-ui.data-item label="SHA-256 de evaluación" :value="$predictive['evidence_sha256']" class="[&_dd]:font-mono" />
                    <x-ui.data-item label="SHA-256 de procedencia" :value="$predictive['provenance_sha256']" class="[&_dd]:font-mono" />
                    <x-ui.data-item label="SHA-256 del manifiesto" :value="$model['source']['sha256']" class="[&_dd]:font-mono" />
                    <x-ui.data-item label="SHA-256 del artefacto" :value="$model['source']['artifact_sha256']" class="[&_dd]:font-mono" />
                </dl>
            </x-ui.panel>
        @else
            <x-ui.alert tone="error" icon="circle-alert">
                La información histórica del modelo no está disponible.
            </x-ui.alert>
        @endif
    </div>
</x-layouts.app>
