/**
 * AI Tools Suite — Sidebar Navigation Logic
 * Handles collapse/expand, mobile hamburger, and active link highlighting.
 */

(function() {
    'use strict';

    const SIDEBAR_KEY = 'ai-tools-sidebar';
    const sidebar = document.getElementById('sidebar');
    const mainContent = document.getElementById('main-content');
    const overlay = document.getElementById('sidebar-overlay');

    let isCollapsed = localStorage.getItem(SIDEBAR_KEY) === 'true';

    // ─── Apply Sidebar State ──────────────────────────────────────

    function applySidebarState() {
        if (!sidebar) return;

        const labels = sidebar.querySelectorAll('.sidebar-label');
        const collapseIcon = sidebar.querySelector('.sidebar-collapse-icon');

        if (isCollapsed) {
            sidebar.classList.remove('w-[260px]');
            sidebar.classList.add('w-[72px]');
            mainContent?.classList.remove('ml-[260px]');
            mainContent?.classList.add('ml-[72px]');
            labels.forEach(l => l.classList.add('hidden'));
            if (collapseIcon) collapseIcon.classList.add('rotate-180');
        } else {
            sidebar.classList.remove('w-[72px]');
            sidebar.classList.add('w-[260px]');
            mainContent?.classList.remove('ml-[72px]');
            mainContent?.classList.add('ml-[260px]');
            labels.forEach(l => l.classList.remove('hidden'));
            if (collapseIcon) collapseIcon.classList.remove('rotate-180');
        }
    }

    // ─── Toggle ───────────────────────────────────────────────────

    function toggleSidebar() {
        isCollapsed = !isCollapsed;
        localStorage.setItem(SIDEBAR_KEY, isCollapsed);
        applySidebarState();
    }

    // ─── Mobile Toggle ────────────────────────────────────────────

    function toggleMobileSidebar() {
        if (!sidebar || !overlay) return;
        const isHidden = sidebar.classList.contains('hidden');
        sidebar.classList.toggle('hidden', !isHidden);
        overlay.classList.toggle('hidden', !isHidden);
        document.body.classList.toggle('overflow-hidden', isHidden);
    }
    window.toggleMobileSidebar = toggleMobileSidebar;

    // ─── Active Link Highlighting ─────────────────────────────────

    function highlightActiveLink() {
        const currentPath = window.location.pathname;
        const links = sidebar?.querySelectorAll('.sidebar-link');
        if (!links) return;

        links.forEach(link => {
            const href = link.getAttribute('href');
            if (!href) return;

            const isActive = currentPath === href ||
                (href !== '/' && currentPath.startsWith(href));

            // Reset styles
            link.classList.remove(
                'bg-primary-500/10', 'text-primary-400',
                'border', 'border-primary-500/20',
                'bg-primary-100', 'text-primary-700',
                'active-indicator'
            );
            link.style.color = '';

            if (isActive) {
                // Remove active dot if exists
                const dot = link.querySelector('.ml-auto');
                if (dot) dot.remove();

                const isLight = document.documentElement.getAttribute('data-theme') === 'light';
                if (isLight) {
                    link.classList.add('bg-primary-100', 'text-primary-700');
                } else {
                    link.classList.add('bg-primary-500/10', 'text-primary-400', 'border', 'border-primary-500/20');
                }
                // Add active dot (only when expanded)
                if (!isCollapsed) {
                    const dot = document.createElement('span');
                    dot.className = 'ml-auto w-1.5 h-1.5 rounded-full bg-primary-400';
                    link.appendChild(dot);
                }
            } else {
                link.style.color = 'var(--text-muted)';
            }
        });
    }

    // ─── Responsive ───────────────────────────────────────────────

    function handleResponsive() {
        if (window.innerWidth < 1024) {
            if (sidebar) sidebar.classList.add('hidden');
        } else {
            if (sidebar) {
                sidebar.classList.remove('hidden');
                applySidebarState();
            }
            if (overlay) overlay.classList.add('hidden');
            document.body.classList.remove('overflow-hidden');
        }
    }

    // ─── Initialize ───────────────────────────────────────────────

    document.addEventListener('DOMContentLoaded', function() {
        applySidebarState();
        highlightActiveLink();
        handleResponsive();

        const collapseBtn = document.getElementById('sidebar-collapse-btn');
        if (collapseBtn) {
            collapseBtn.addEventListener('click', function(e) {
                e.stopPropagation();
                toggleSidebar();
                // Re-add active dot based on new state
                highlightActiveLink();
            });
        }

        const mobileBtn = document.getElementById('mobile-menu-btn');
        if (mobileBtn) {
            mobileBtn.addEventListener('click', toggleMobileSidebar);
        }

        // Handle overlay click to close mobile sidebar
        if (overlay) {
            overlay.addEventListener('click', toggleMobileSidebar);
        }

        // Window resize
        let resizeTimer;
        window.addEventListener('resize', function() {
            clearTimeout(resizeTimer);
            resizeTimer = setTimeout(handleResponsive, 150);
        });
    });
})();
