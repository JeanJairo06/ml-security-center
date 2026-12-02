<div {{ $attributes->class('ui-panel min-w-0 p-4 sm:p-6') }}>
    @isset($heading)
        <div {{ $heading->attributes->class('mb-4 text-lg font-semibold') }}>{{ $heading }}</div>
    @endisset
    {{ $slot }}
</div>
