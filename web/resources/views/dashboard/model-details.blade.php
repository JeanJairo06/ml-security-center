<x-ui.panel>
    <x-slot:heading>
        @if ($modelPage ?? false)
            <h2>Ficha técnica</h2>
        @else
            <h3>Modelo de referencia</h3>
        @endif
    </x-slot:heading>
    <dl class="grid grid-cols-2 gap-3">
        <x-ui.data-item label="Paquete" :value="$model['candidate_id'].' v'.$model['bundle_version']" />
        <x-ui.data-item label="Representación" :value="$model['representation_id']" />
        <x-ui.data-item label="Modelo" :value="$model['model_id'].' · C='.$number($model['regularization_c'])" />
        <x-ui.data-item label="Entrenamiento" :value="$model['dataset_role']" />
        <x-ui.data-item label="Características" :value="$number($model['n_features'])" />
        @if ($modelPage ?? false)
            <x-ui.data-item label="Clases" :value="implode(', ', array_map(fn ($class) => ['benign' => 'Benigno', 'sqli' => 'SQLi', 'xss' => 'XSS'][$class], $model['classes']))" />
        @endif
        <x-ui.data-item label="Contrato" :value="$model['contract_version']" />
    </dl>
    <p class="mt-4 break-words text-xs text-ui-muted">Fuente: {{ $model['source']['path'] }}</p>
    <p class="mt-2 text-xs text-ui-muted">DS05 corresponde a validación interna. La evaluación externa queda pendiente.</p>
    <x-ui.alert tone="warning" class="mt-3">
        Registro de ejecución única: {{ $predictive['execution_lock']['value'] ?? 'pendiente de cotejo' }}.
    </x-ui.alert>
</x-ui.panel>
