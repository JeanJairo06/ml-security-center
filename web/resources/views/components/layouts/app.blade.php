@props(['title'])

<!DOCTYPE html>
<html lang="es" data-theme="ml-security-center">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{{ $title }} | ML Security Center</title>
    @fonts
    @vite(['resources/css/app.css', 'resources/js/app.js'])
    @livewireStyles
</head>
<body class="bg-ui-canvas font-sans text-ui-text antialiased">
    <div x-data="appNavigation" x-bind:data-pinned="pinned"
         x-on:keydown.escape.window="closeMobile()" class="min-h-dvh">
        <a href="#contenido-principal" x-bind:inert="mobileOpen"
           class="sr-only z-50 rounded-md bg-ui-surface p-3 text-ui-link focus:not-sr-only focus:fixed focus:top-2 focus:left-2">
            Saltar al contenido
        </a>

        <div x-cloak x-show="mobileOpen" x-on:click="closeMobile()"
             x-transition.opacity.duration.300ms
             aria-hidden="true" class="app-backdrop fixed inset-0 z-30 bg-ui-text/80 md:hidden"></div>

        <x-layouts.sidebar />

        <div x-bind:inert="mobileOpen" class="app-content flex min-h-dvh min-w-0 flex-col">
            <header x-cloak x-show="!desktop"
                    class="grid h-16 shrink-0 grid-cols-[2.75rem_1fr_2.75rem] items-center border-b border-ui-divider bg-ui-surface px-4">
                <button type="button" x-ref="opener" x-on:click="openMobile()"
                        aria-label="Abrir navegación" aria-controls="navegacion-principal" aria-expanded="false"
                        x-bind:aria-expanded="mobileOpen"
                        class="grid size-11 cursor-pointer place-items-center rounded-md hover:bg-ui-canvas">
                    <x-ui.icon name="menu" class="size-6" />
                </button>
                <span class="text-center font-semibold">ML Security Center</span>
            </header>

            <main id="contenido-principal" tabindex="-1" class="flex min-w-0 flex-1 flex-col">
                {{ $slot }}
            </main>
        </div>
    </div>

    @livewireScriptConfig
</body>
</html>
