<x-layouts.app title="Aplicaciones autorizadas">
    <div class="mx-auto w-full max-w-7xl space-y-6 p-4 sm:p-6">
        <header class="flex flex-wrap items-center justify-between gap-3 border-b border-ui-divider pb-4">
            <div>
                <h1 class="text-2xl font-semibold">Aplicaciones autorizadas</h1>
                <p class="mt-1 text-sm text-ui-muted">Registro local de integraciones y sus métricas observacionales agregadas.</p>
            </div>
            <form method="POST" action="{{ route('oe6.applications.logout') }}">
                @csrf
                <button type="submit" class="btn btn-secondary btn-sm">Cerrar sesión administrativa</button>
            </form>
        </header>

        @if (session('status'))
            <x-ui.alert tone="success" icon="circle-check">{{ session('status') }}</x-ui.alert>
        @endif
        @if ($errors->has('applications'))
            <x-ui.alert tone="error" icon="circle-alert">{{ $errors->first('applications') }}</x-ui.alert>
        @endif

        @if ($oneTimeCredential)
            <section class="space-y-3 rounded-xl border border-ui-warning bg-ui-surface p-5" aria-labelledby="credential-title">
                <h2 id="credential-title" class="font-semibold">Identidad generada · mostrar una sola vez</h2>
                <p class="text-sm text-ui-muted">Copia la clave ahora y guárdala en el gestor de secretos local. Solo se conserva su huella; no se volverá a mostrar.</p>
                <dl class="grid gap-2 text-sm sm:grid-cols-[10rem_1fr]">
                    <dt class="font-medium">ID de integración</dt><dd class="break-all font-mono">{{ $oneTimeCredential['integration_id'] ?? '—' }}</dd>
                    <dt class="font-medium">Clave de integración</dt><dd class="break-all font-mono" data-testid="one-time-key">{{ $oneTimeCredential['integration_key'] ?? '—' }}</dd>
                </dl>
            </section>
        @endif

        <section class="rounded-xl border border-ui-divider bg-ui-surface p-5" aria-labelledby="register-title">
            <h2 id="register-title" class="mb-4 text-lg font-semibold">Registrar aplicación autorizada</h2>
            <form method="POST" action="{{ route('oe6.applications.store') }}" class="flex flex-wrap items-end gap-3">
                @csrf
                <div class="min-w-64 flex-1">
                    <x-ui.field as="input" id="display-name" name="display_name" label="Alias de aplicación (sin nombres personales ni datos personales)"
                                value="{{ old('display_name') }}" maxlength="100" required />
                </div>
                <label class="flex items-center gap-2 text-sm">
                    <input type="checkbox" name="authorization_confirmed" value="1" required>
                    Confirmo que existe autorización expresa para evaluar esta aplicación.
                </label>
                <button type="submit" class="btn btn-primary">Registrar y generar identidad</button>
            </form>
            @error('display_name')<p class="mt-2 text-sm text-ui-error" role="alert">{{ $message }}</p>@enderror
            @error('authorization_confirmed')<p class="mt-2 text-sm text-ui-error" role="alert">{{ $message }}</p>@enderror
        </section>

        @if ($applications === null)
            <x-ui.alert tone="error" icon="circle-alert">No están disponibles los agregados del servicio local de observación.</x-ui.alert>
        @elseif (count($applications) === 0)
            <x-ui.alert tone="neutral" icon="info">Aún no hay aplicaciones registradas. No se conectó ninguna aplicación externa.</x-ui.alert>
        @else
            <section class="space-y-3" aria-labelledby="applications-title">
                <h2 id="applications-title" class="text-lg font-semibold">Resumen por aplicación</h2>
                <div class="grid gap-4 xl:grid-cols-2">
                    @foreach ($applications as $application)
                        <article class="space-y-4 rounded-xl border border-ui-divider bg-ui-surface p-5">
                            <header class="flex flex-wrap items-start justify-between gap-3">
                                <div>
                                    <h3 class="font-semibold">{{ $application['display_name'] }}</h3>
                                    <p class="mt-1 break-all font-mono text-xs text-ui-muted">{{ $application['integration_id'] }}</p>
                                </div>
                                <span class="rounded-full bg-ui-canvas px-3 py-1 text-xs font-semibold">{{ ucfirst($application['status']) }}</span>
                            </header>
                            <dl class="grid grid-cols-2 gap-3 text-sm sm:grid-cols-3 xl:grid-cols-6">
                                <div><dt class="text-ui-muted">Habilitación de integración</dt><dd class="mt-1 font-medium">{{ ucfirst($application['availability']) }}</dd></div>
                                <div><dt class="text-ui-muted">Observaciones</dt><dd class="mt-1 font-medium">{{ number_format((int) $application['observations'], 0, ',', ' ') }}</dd></div>
                                <div><dt class="text-ui-muted">Clasificaciones</dt><dd class="mt-1 font-medium">{{ number_format((int) $application['classifications'], 0, ',', ' ') }}</dd></div>
                                <div><dt class="text-ui-muted">Errores</dt><dd class="mt-1 font-medium">{{ number_format((int) $application['errors'], 0, ',', ' ') }}</dd></div>
                                <div><dt class="text-ui-muted">Excluidas</dt><dd class="mt-1 font-medium">{{ number_format((int) ($application['excluded'] ?? 0), 0, ',', ' ') }}</dd></div>
                                <div><dt class="text-ui-muted">Pendientes</dt><dd class="mt-1 font-medium">{{ number_format((int) ($application['pending'] ?? 0), 0, ',', ' ') }}</dd></div>
                            </dl>
                             <p class="text-xs text-ui-muted">Última observación: {{ $application['last_observation_at'] ?? 'sin observaciones' }}</p>
                            <a href="{{ route('oe6.applications.detail', $application['integration_id']) }}"
                               class="btn btn-secondary btn-sm">Ver resultados y actividad</a>
                            @if ($application['status'] !== 'revoked')
                                <div class="flex flex-wrap gap-2 border-t border-ui-divider pt-3">
                                    @if ($application['status'] === 'active')
                                        <form method="POST" action="{{ route('oe6.applications.status', $application['integration_id']) }}">
                                            @csrf @method('PATCH')<input type="hidden" name="status" value="inactive">
                                            <button class="btn btn-secondary btn-sm" type="submit">Desactivar</button>
                                        </form>
                                    @else
                                        <form method="POST" action="{{ route('oe6.applications.status', $application['integration_id']) }}">
                                            @csrf @method('PATCH')<input type="hidden" name="status" value="active">
                                            <button class="btn btn-secondary btn-sm" type="submit">Activar</button>
                                        </form>
                                    @endif
                                    <form method="POST" action="{{ route('oe6.applications.status', $application['integration_id']) }}">
                                        @csrf @method('PATCH')<input type="hidden" name="status" value="revoked">
                                        <button class="btn btn-secondary btn-sm" type="submit">Revocar identidad</button>
                                    </form>
                                </div>
                            @endif
                        </article>
                    @endforeach
                </div>
                <p class="text-xs text-ui-muted">La habilitación indica si la identidad puede admitir observaciones. No mide la disponibilidad ni la salud de la aplicación.</p>
            </section>
        @endif

        <section class="space-y-3" aria-labelledby="audit-title">
            <h2 id="audit-title" class="text-lg font-semibold">Trazabilidad administrativa reciente</h2>
            @if (count($audit) === 0)
                <p class="rounded-xl border border-ui-divider bg-ui-surface p-4 text-sm text-ui-muted">Sin eventos administrativos.</p>
            @else
                <div class="overflow-x-auto rounded-xl border border-ui-divider bg-ui-surface">
                    <table class="w-full text-left text-sm">
                        <thead><tr class="border-b border-ui-divider"><th class="p-3">Fecha</th><th class="p-3">Aplicación</th><th class="p-3">Acción</th><th class="p-3">Estado</th><th class="p-3">Actor</th></tr></thead>
                        <tbody>
                            @foreach ($audit as $entry)
                                <tr class="border-b border-ui-divider last:border-0">
                                    <td class="p-3">{{ $entry['occurred_at'] }}</td><td class="break-all p-3 font-mono text-xs">{{ $entry['integration_id'] }}</td>
                                    <td class="p-3">{{ $entry['action'] }}</td><td class="p-3">{{ $entry['previous_status'] ?? '—' }} → {{ $entry['new_status'] }}</td><td class="p-3">{{ $entry['actor_id'] }}</td>
                                </tr>
                            @endforeach
                        </tbody>
                    </table>
                </div>
            @endif
        </section>
    </div>
</x-layouts.app>
