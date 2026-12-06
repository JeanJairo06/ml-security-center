<x-layouts.app title="Administración de aplicaciones">
    <div class="mx-auto w-full max-w-lg space-y-6 p-4 sm:p-6">
        <header class="space-y-2">
            <h1 class="text-2xl font-semibold">Administración protegida</h1>
            <p class="text-sm text-ui-muted">Acceso local a la gestión de aplicaciones autorizadas.</p>
        </header>

        @if (! $configured)
            <x-ui.alert tone="error" icon="circle-alert">
                La administración está deshabilitada. Configura OE6_ADMIN_PASSWORD_HASH fuera del repositorio.
            </x-ui.alert>
        @else
            <form method="POST" action="{{ route('oe6.admin.authenticate') }}" class="space-y-4 rounded-xl border border-ui-divider bg-ui-surface p-5">
                @csrf
                <x-ui.field as="input" id="admin-password" name="password" label="Clave de administración"
                            type="password" autocomplete="current-password" required />
                @error('password')
                    <p class="text-sm text-ui-error" role="alert">{{ $message }}</p>
                @enderror
                <button type="submit" class="btn btn-primary">Ingresar</button>
            </form>
        @endif
    </div>
</x-layouts.app>
