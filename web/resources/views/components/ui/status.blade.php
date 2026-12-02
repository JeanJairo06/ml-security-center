@props(['as', 'tone' => 'info', 'icon' => null])

<div {{ $attributes->class([
    'badge h-auto whitespace-normal py-0.5' => $as === 'badge',
    'alert flex items-start gap-2' => $as === 'alert',
    'ui-status-info' => $tone === 'info',
    'ui-status-success' => $tone === 'success',
    'ui-status-warning' => $tone === 'warning',
    'ui-status-error' => $tone === 'error',
    'bg-ui-canvas text-ui-muted' => $tone === 'neutral',
])->merge($as === 'alert' ? ['role' => $tone === 'error' ? 'alert' : 'status'] : []) }}>
    @if ($icon)
        <x-ui.icon :name="$icon" class="size-4" />
    @endif
    <span class="min-w-0 wrap-break-word">{{ $slot }}</span>
</div>
