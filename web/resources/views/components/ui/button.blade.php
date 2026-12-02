@props(['variant' => 'primary', 'icon' => null, 'loading' => false, 'disabled' => false])

<button {{ $attributes->except(['aria-busy'])->class([
    'btn',
    'btn-primary' => $variant === 'primary',
    'btn-outline text-ui-text' => $variant === 'secondary',
    'btn-ghost' => $variant === 'ghost',
    'btn-error' => $variant === 'danger',
])->merge(['type' => 'button']) }}
    @disabled($disabled || $loading) @if ($loading) aria-busy="true" @endif>
    @if ($loading)
        <span class="loading loading-spinner loading-xs motion-reduce:animate-none" aria-hidden="true"></span>
    @elseif ($icon)
        <x-ui.icon :name="$icon" class="size-4" />
    @endif
    {{ $slot }}
</button>
