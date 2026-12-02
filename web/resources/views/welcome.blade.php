<x-layouts.app title="Dashboard">
    <div class="mx-auto w-full max-w-7xl space-y-6 p-4 sm:p-6">
        <header class="flex flex-wrap items-center justify-between gap-3 border-b border-ui-divider pb-4">
            <div class="flex flex-wrap items-center gap-3">
                <h1 class="text-2xl font-semibold">Dashboard</h1>
                @if ($dashboard)
                    <x-ui.badge tone="neutral">{{ $dashboard['model']['candidate_id'] }} v{{ $dashboard['model']['bundle_version'] }}</x-ui.badge>
                @endif
            </div>
            <div class="flex flex-wrap items-start gap-3">
                <x-ui.engine-availability />
                <a href="{{ route('laboratory.index') }}" class="btn btn-primary btn-sm">
                    <x-ui.icon name="flask-conical" class="size-4" />
                    Abrir laboratorio
                </a>
            </div>
        </header>

        @if ($dashboard)
            @php
                $number = static fn ($value, int $decimals = 0) => $value === null
                    ? '—'
                    : number_format((float) $value, $decimals, ',', ' ');
                $percent = static fn ($value, int $decimals = 2) => $value === null
                    ? '—'
                    : $number((float) $value * 100, $decimals).' %';
            @endphp
            @include('dashboard.predictive', ['predictive' => $dashboard['predictive'], 'model' => $dashboard['model']])
            @include('dashboard.performance', ['benchmark' => $dashboard['mvp0504'], 'fi06' => $dashboard['fi06']])
        @else
            <x-ui.alert tone="error" icon="circle-alert">
                Los indicadores históricos no están disponibles. El Laboratorio sigue accesible.
            </x-ui.alert>
        @endif
    </div>
</x-layouts.app>
