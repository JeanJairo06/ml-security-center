@props(['as', 'id', 'name', 'label', 'value' => null, 'help' => null, 'error' => null, 'errorKey' => null])

@php
    $error ??= ($errors ?? null)?->first($errorKey ?? $name);
    $describedBy = trim(implode(' ', array_filter([
        $attributes->get('aria-describedby'),
        filled($help) ? $id.'-help' : null,
        filled($error) ? $id.'-error' : null,
    ])));
    $control = $attributes->except(['aria-describedby', 'aria-invalid'])->class([
        'w-full bg-ui-surface text-sm text-ui-text',
        'input' => $as === 'input',
        'select' => $as === 'select',
        'textarea' => $as === 'textarea',
    ])->merge(filled($error) ? ['aria-invalid' => 'true'] : $attributes->only('aria-invalid')->getAttributes())
      ->merge($describedBy !== '' ? ['aria-describedby' => $describedBy] : []);
@endphp

<div class="min-w-0">
    <label for="{{ $id }}" class="mb-1 block text-sm font-medium text-ui-muted">{{ $label }}</label>

    @if ($as === 'select')
        <select id="{{ $id }}" name="{{ $name }}" {{ $control }}>{{ $slot }}</select>
    @elseif ($as === 'textarea')
        <textarea id="{{ $id }}" name="{{ $name }}" {{ $control->merge(['rows' => 3]) }}>
{{ $value }}</textarea>
    @else
        <input id="{{ $id }}" name="{{ $name }}" value="{{ $value }}" {{ $control->merge(['type' => 'text']) }}>
    @endif

    @if (filled($help))
        <p id="{{ $id }}-help" class="mt-1 text-xs text-ui-muted">{{ $help }}</p>
    @endif
    @if (filled($error))
        <p id="{{ $id }}-error" class="mt-1 text-xs text-ui-error">{{ $error }}</p>
    @endif
</div>
