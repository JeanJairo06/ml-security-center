@props(['href', 'active', 'icon', 'label'])

<a href="{{ $href }}" aria-label="{{ $label }}" data-tooltip="{{ $label }}"
   @if ($active) aria-current="page" @endif
   class="app-sidebar-item flex min-h-10 items-center rounded-md px-5 text-sm font-medium hover:bg-ui-primary-hover">
    <x-ui.icon :name="$icon" />
    <span aria-hidden="true" class="app-sidebar-label ms-3">{{ $label }}</span>
</a>
