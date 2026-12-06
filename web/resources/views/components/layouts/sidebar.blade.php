<aside id="navegacion-principal" x-ref="sidebar"
       x-bind:data-open="mobileOpen" x-bind:data-expanded="expanded"
       x-bind:inert="!desktop && !mobileOpen"
       x-bind:role="mobileOpen ? 'dialog' : null"
       x-bind:aria-modal="mobileOpen ? 'true' : null" aria-label="Navegación principal"
       x-on:pointerenter="beginHover($event)" x-on:pointerleave="endHover()"
       x-on:focusin="keyboardInside = $event.target.matches(':focus-visible')"
       x-on:focusout="if (!$el.contains($event.relatedTarget)) keyboardInside = false"
       x-on:keydown.tab="wrapFocus($event, $focus)"
       class="app-sidebar ui-on-primary fixed inset-y-0 start-0 z-40 flex flex-col bg-ui-primary text-ui-surface">
    <div class="flex h-16 shrink-0 items-center border-b border-ui-surface/20 px-4 md:px-6">
        <span aria-hidden="true"
              class="grid size-8 shrink-0 place-items-center rounded-md bg-ui-highlight text-xs font-bold text-ui-primary">ML</span>
        <span class="app-sidebar-label ms-3 text-xs font-semibold md:text-sm">ML Security Center</span>

        <button type="button" x-ref="closer" x-cloak x-show="!desktop" x-on:click="closeMobile()"
                aria-label="Cerrar navegación"
                class="ms-auto grid size-11 shrink-0 cursor-pointer place-items-center rounded-md hover:bg-ui-primary-hover">
            <x-ui.icon name="x" class="size-6" />
        </button>
    </div>

    <div x-cloak x-show="desktop" class="shrink-0 border-b border-ui-surface/20 px-2 py-2">
        <button type="button" x-on:click="togglePin()" x-bind:aria-pressed="pinned"
                aria-label="Anclar menú lateral" aria-pressed="false"
                class="app-sidebar-item flex min-h-10 w-full cursor-pointer items-center rounded-md px-5 text-xs font-medium hover:bg-ui-primary-hover"
                data-tooltip="Anclar menú lateral">
            <x-ui.icon name="pin" x-bind:class="{ 'rotate-45 text-ui-highlight': pinned }" />
            <span aria-hidden="true" class="app-sidebar-label ms-3" x-text="pinned ? 'Desanclar' : 'Anclar'">Anclar</span>
        </button>
    </div>

    <nav aria-label="Secciones" class="app-sidebar-scroll min-h-0 flex-1 space-y-1 overflow-x-hidden overflow-y-auto px-2 py-4">
        <x-layouts.sidebar-link :href="url('/')" :active="request()->route()?->uri() === '/'" icon="house" label="Inicio" />
        <x-layouts.sidebar-link :href="route('model.index')"
                                :active="request()->routeIs('model.index')"
                                icon="info" label="Modelo" />
        <x-layouts.sidebar-link :href="route('laboratory.index')"
                                :active="request()->routeIs('laboratory.index')"
                                icon="flask-conical" label="Laboratorio HTTP" />
        <x-layouts.sidebar-link :href="route('oe6.applications.index')"
                                :active="request()->routeIs('oe6.applications.*')"
                                icon="info" label="Aplicaciones" />
    </nav>
</aside>
