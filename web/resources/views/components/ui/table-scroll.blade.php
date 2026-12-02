@props(['label'])

<div tabindex="0" role="region" aria-label="{{ $label }}" {{ $attributes->class('max-w-full overflow-x-auto rounded-md border border-ui-divider') }}>
    <table class="w-full border-collapse text-sm tabular-nums [&_th]:px-3 [&_th]:py-2 [&_td]:px-3 [&_td]:py-2 [&_tr]:border-b [&_tr]:border-ui-divider [&_thead]:bg-ui-canvas [&_th]:text-left">
        <caption class="sr-only">{{ $label }}</caption>
        {{ $slot }}
    </table>
</div>
