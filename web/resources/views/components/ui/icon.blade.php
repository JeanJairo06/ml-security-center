@props(['name'])

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none"
     stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"
     aria-hidden="true" focusable="false" {{ $attributes->class('size-5 shrink-0') }}>
    <use href="{{ asset('icons/lucide.svg') }}#{{ $name }}"></use>
</svg>
