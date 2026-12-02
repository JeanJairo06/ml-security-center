<div x-data="engineAvailability" data-status-url="{{ route('laboratory.status', [], false) }}"
     data-icon-sprite="{{ asset('icons/lucide.svg') }}" class="min-w-0">
    <div class="flex flex-wrap items-center gap-2">
        <div id="engine-status" role="status" aria-atomic="true"
             class="badge h-auto whitespace-normal py-0.5" :class="presentation.tone">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none"
                 stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"
                 aria-hidden="true" focusable="false" class="size-4 shrink-0">
                <use href="{{ asset('icons/lucide.svg') }}#refresh-cw"
                     :href="$root.dataset.iconSprite + '#' + presentation.icon"></use>
            </svg>
            <span x-text="presentation.label">Comprobando disponibilidad…</span>
        </div>
        <x-ui.button id="refresh-status" variant="secondary" icon="refresh-cw" class="btn-sm"
                     x-on:click="check()" x-bind:disabled="pending" disabled>Actualizar</x-ui.button>
    </div>
    <p x-cloak x-show="completedAt" class="mt-1 text-xs text-ui-muted">
        Última comprobación:
        <time x-bind:datetime="completedAt?.toISOString()" x-text="completedLabel"></time>
        (Lima)
    </p>
</div>
