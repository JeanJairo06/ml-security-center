@props(['title', 'groups', 'series', 'max', 'unit', 'unitSingular' => null, 'decimals' => 2])

<figure {{ $attributes->class('min-w-0 space-y-3') }}>
    <figcaption class="font-semibold">{{ $title }}</figcaption>
    <p class="text-xs text-ui-muted">Escala de 0 a {{ number_format($max, 0, ',', ' ') }} {{ $unit }}</p>
    <div class="space-y-3">
        @foreach ($groups as $group => $values)
            <div class="space-y-1 border-t border-ui-divider pt-2">
                <h4 class="text-sm font-semibold">{{ $group }}</h4>
                @foreach ($series as $key => $label)
                    @php($value = $values[$key] ?? null)
                    <div class="grid grid-cols-[5rem_minmax(0,1fr)_auto] items-center gap-2 text-xs">
                        <span class="text-ui-muted">{{ $label }}</span>
                        <span aria-hidden="true" class="h-1.5 overflow-hidden rounded-full bg-ui-divider">
                            @if ($value !== null)
                                <span class="block h-full rounded-full bg-ui-link" style="width: {{ max(0, min(100, $value / $max * 100)) }}%"></span>
                            @endif
                        </span>
                        <span class="tabular-nums">{{ $value === null ? '—' : number_format($value, $decimals, ',', ' ').' '.($value === 1 ? ($unitSingular ?? $unit) : $unit) }}</span>
                    </div>
                @endforeach
            </div>
        @endforeach
    </div>
</figure>
