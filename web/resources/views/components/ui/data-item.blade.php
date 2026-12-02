@props(['label', 'value' => '—', 'icon' => null, 'muted' => false])

<div {{ $attributes->class('min-w-0') }}>
    <dt class="mb-1 flex items-center gap-2 text-xs font-semibold tracking-wide text-ui-muted uppercase">
        @if ($icon)
            <x-ui.icon :name="$icon" class="size-4" />
        @endif
        {{ $label }}
    </dt>
    <dd @class(['wrap-break-word text-sm font-medium', 'text-ui-muted' => $muted])>{{ $value }}</dd>
</div>
