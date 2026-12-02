<x-layouts.app title="Inicio">
    <div class="mx-auto w-full max-w-7xl space-y-4 p-4 sm:p-6">
        <h1 class="text-2xl font-semibold">Inicio</h1>

        <x-ui.panel class="max-w-2xl">
            <x-slot:heading class="flex flex-wrap items-center justify-between gap-2">
                <h2>Laboratorio HTTP</h2>
                <x-ui.badge tone="neutral">F03 v1.2</x-ui.badge>
            </x-slot:heading>
            <p class="mb-4 text-sm text-ui-muted">Clasifica solicitudes HTTP sintéticas y consulta los tiempos de procesamiento.</p>
            <a href="{{ route('laboratory.index') }}" class="btn btn-primary">
                <x-ui.icon name="flask-conical" class="size-4" />
                Abrir laboratorio
            </a>
        </x-ui.panel>
    </div>
</x-layouts.app>
