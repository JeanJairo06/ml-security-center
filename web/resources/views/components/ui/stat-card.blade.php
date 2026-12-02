@props(['label', 'value', 'icon' => null, 'valueId' => null])

<div {{ $attributes->class('min-w-0 rounded-lg bg-ui-canvas p-4') }}>
    <p class="mb-1 text-xs text-ui-muted">{{ $label }}</p>
    <div class="flex items-start gap-2 text-lg font-semibold tabular-nums">
        @if ($icon)
            <x-ui.icon :name="$icon" class="mt-1 size-4 text-ui-muted" />
        @endif
        <span @if ($valueId) id="{{ $valueId }}" @endif class="min-w-0 wrap-break-word">{{ $value }}</span>
    </div>
</div>
