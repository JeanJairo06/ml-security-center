<x-layouts.app title="Inicio">
    <div class="mx-auto w-full max-w-7xl p-6">
        <h1 class="text-2xl font-semibold">Inicio</h1>

        <section class="ui-panel mt-5 max-w-lg p-5">
            <h2 class="text-lg font-semibold">Laboratorio HTTP</h2>
            <p class="mt-1 text-sm text-ui-muted">Clasifica solicitudes HTTP sintéticas con F03 v1.2.</p>

            <a href="{{ route('laboratory.index') }}" class="btn btn-primary mt-4">
                <x-ui.icon name="flask-conical" class="size-4" />
                Abrir laboratorio
            </a>
        </section>
    </div>
</x-layouts.app>
