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

        <section class="rounded-xl border border-ui-divider bg-ui-surface p-5" aria-labelledby="oe6-applications-title">
            <div class="flex flex-wrap items-center justify-between gap-4">
                <div>
                    <h2 id="oe6-applications-title" class="text-lg font-semibold">Aplicaciones autorizadas</h2>
                    <p class="mt-1 text-sm text-ui-muted">Administra identidades revocables y consulta resultados observacionales agregados.</p>
                </div>
                <a href="{{ route('oe6.applications.index') }}" class="btn btn-secondary btn-sm">Abrir administración</a>
            </div>
        </section>

        @if ($dashboard)
            @include('dashboard.predictive', ['predictive' => $dashboard['predictive'], 'model' => $dashboard['model']])
            @include('dashboard.performance', ['benchmark' => $dashboard['mvp0504'], 'fi06' => $dashboard['fi06']])
        @else
            <x-ui.alert tone="error" icon="circle-alert">
                Los indicadores históricos no están disponibles. El Laboratorio sigue accesible.
            </x-ui.alert>
        @endif
    </div>
</x-layouts.app>
