const pinKey = 'ml-security-center.sidebar.pinned';

export default function appNavigation() {
    const desktopViewport = window.matchMedia('(min-width: 48rem)');
    let hoverTimer;
    let viewportListener;

    return {
        desktop: desktopViewport.matches,
        mobileOpen: false,
        pinned: false,
        hovered: false,
        keyboardInside: false,

        get expanded() {
            return !this.desktop || this.pinned || this.hovered || this.keyboardInside;
        },

        init() {
            try {
                this.pinned = window.localStorage.getItem(pinKey) === 'true';
            } catch {
                this.pinned = false;
            }

            viewportListener = ({ matches }) => this.updateViewport(matches);
            desktopViewport.addEventListener('change', viewportListener);
        },

        destroy() {
            desktopViewport.removeEventListener('change', viewportListener);
            window.clearTimeout(hoverTimer);
        },

        togglePin() {
            this.pinned = !this.pinned;

            try {
                window.localStorage.setItem(pinKey, String(this.pinned));
            } catch {
                // The preference stays active until the page is unloaded.
            }
        },

        beginHover(event) {
            if (this.desktop && event.pointerType === 'mouse') {
                hoverTimer = window.setTimeout(() => {
                    this.hovered = true;
                }, 300);
            }
        },

        endHover() {
            window.clearTimeout(hoverTimer);
            this.hovered = false;
        },

        openMobile() {
            if (!this.desktop) {
                this.mobileOpen = true;
                this.$nextTick(() => {
                    if (this.mobileOpen) {
                        this.$refs.closer.focus();
                    }
                });
            }
        },

        closeMobile() {
            if (this.mobileOpen) {
                this.mobileOpen = false;
                this.$nextTick(() => this.$refs.opener.focus());
            }
        },

        wrapFocus(event, focus) {
            if (!this.mobileOpen) {
                return;
            }

            const controls = focus.focusables().filter(element => element.tabIndex >= 0 && element.getClientRects().length);
            const first = controls[0];
            const last = controls.at(-1);

            if (event.target === (event.shiftKey ? first : last)) {
                event.preventDefault();
                (event.shiftKey ? last : first).focus();
            }
        },

        updateViewport(desktop) {
            const focused = document.activeElement;
            const focusWasInSidebar = this.$refs.sidebar.contains(focused);
            const focusWasOnMobileControl = focused === this.$refs.opener || focused === this.$refs.closer;
            this.desktop = desktop;
            this.mobileOpen = false;
            this.keyboardInside = desktop && focusWasInSidebar && focused.matches(':focus-visible');
            this.endHover();

            if (!desktop && focusWasInSidebar) {
                this.$nextTick(() => this.$refs.opener.focus());
            } else if (desktop && focusWasOnMobileControl) {
                this.$nextTick(() => this.$refs.sidebar.querySelector('[aria-current="page"]')?.focus());
            }
        },
    };
}
