/**
 * AI Tools Suite — Shared JavaScript Utilities
 * Loading states, error handling, score animations, AJAX helpers.
 */

// ─── Global State ────────────────────────────────────────────────────────
const STATE = {
    theme: document.documentElement.getAttribute('data-theme') || 'dark',
    sidebarCollapsed: window.__sidebarCollapsed === true,
};

// ─── Loading States ──────────────────────────────────────────────────────

/**
 * Show a loading spinner inside a container.
 */
function showLoading(containerId, message) {
    const container = $(`#${containerId}`);
    if (!container.length) return;

    container.html(`
        <div class="flex flex-col items-center justify-center py-16 animate-fade-in">
            <div class="animate-spin rounded-full h-12 w-12 border-2 border-primary-400 border-t-transparent"></div>
            <p class="mt-4 text-sm font-medium" style="color:var(--text-muted)">${message || 'Processing...'}</p>
            <div class="mt-6 w-48 h-1.5 rounded-full overflow-hidden" style="background-color:var(--skeleton-bg)">
                <div class="h-full rounded-full bg-primary-400 animate-pulse" style="width:60%"></div>
            </div>
        </div>
    `);
}

/**
 * Hide loading overlay.
 */
function hideLoading(containerId) {
    // The container content is replaced by the render function.
    // This is a no-op since render functions overwrite the container HTML.
}

// ─── Error Display ───────────────────────────────────────────────────────

/**
 * Show an error or warning banner.
 */
function showError(containerId, message, isWarning = false) {
    const container = $(`#${containerId}`);
    if (!container.length) return;

    const icon = isWarning
        ? '<svg class="w-5 h-5 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z"/></svg>'
        : '<svg class="w-5 h-5 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>';

    const bgColor = isWarning ? 'rgba(245,158,11,0.1)' : 'rgba(239,68,68,0.1)';
    const borderColor = isWarning ? 'rgba(245,158,11,0.3)' : 'rgba(239,68,68,0.3)';
    const textColor = isWarning ? '#fbbf24' : '#f87171';

    container.html(`
        <div class="flex items-start gap-3 p-4 rounded-lg border animate-fade-in"
             style="background-color:${bgColor}; border-color:${borderColor}">
            <div style="color:${textColor}">${icon}</div>
            <div class="flex-1 min-w-0">
                <p class="text-sm font-medium" style="color:${textColor}">${message}</p>
            </div>
            <button onclick="$(this).parent().remove()"
                    class="flex-shrink-0 p-1 rounded transition-colors"
                    style="color:${textColor}">
                <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"/>
                </svg>
            </button>
        </div>
    `);
}

/**
 * Show a success banner.
 */
function showSuccess(containerId, message) {
    const container = $(`#${containerId}`);
    if (!container.length) return;

    container.html(`
        <div class="flex items-start gap-3 p-4 rounded-lg border animate-fade-in"
             style="background-color:rgba(74,222,128,0.1); border-color:rgba(74,222,128,0.3)">
            <svg class="w-5 h-5 flex-shrink-0 text-primary-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                <path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
            </svg>
            <p class="text-sm font-medium" style="color:#4ade80">${message}</p>
        </div>
    `);
}

// ─── Theme ────────────────────────────────────────────────────────────────

function toggleTheme() {
    const html = document.documentElement;
    const currentTheme = html.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

    html.setAttribute('data-theme', newTheme);
    html.classList.remove('dark', 'light');
    html.classList.add(newTheme);

    localStorage.setItem('ai-tools-theme', newTheme);
    STATE.theme = newTheme;

    // Update icon visibility — cache refs BEFORE removing classes
    var darkEls = $('.hidden-dark');
    var lightEls = $('.hidden-light');
    darkEls.add(lightEls).removeClass('hidden-dark hidden-light');
    if (newTheme === 'dark') {
        darkEls.addClass('hidden-dark');
    } else {
        lightEls.addClass('hidden-light');
    }
}

// ─── Score Display ────────────────────────────────────────────────────────

function scoreColor(score) {
    if (score >= 75) return 'bg-primary-400';
    if (score >= 50) return 'bg-amber-400';
    return 'bg-red-500';
}

function scoreTextColor(score) {
    if (score >= 75) return '#4ade80';
    if (score >= 50) return '#fbbf24';
    return '#ef4444';
}

function scoreHexColor(score) {
    if (score >= 75) return '#4ade80';
    if (score >= 50) return '#fbbf24';
    return '#ef4444';
}

function animateScoreBar(elementId, target, duration = 1000) {
    const bar = $(`#${elementId}`);
    if (!bar.length) return;

    const color = scoreHexColor(target);
    bar.css({ width: '0%', backgroundColor: color });
    setTimeout(() => {
        bar.css({ width: `${target}%`, transition: `width ${duration}ms cubic-bezier(0.4, 0, 0.2, 1)` });
    }, 100);
}

function animateCount(elementId, target, duration = 1000) {
    const el = $(`#${elementId}`);
    if (!el.length) return;

    const startTime = performance.now();
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        el.text(Math.round(0 + (target - 0) * eased));
        if (progress < 1) requestAnimationFrame(update);
    }
    requestAnimationFrame(update);
}

function createScoreCircle(score, size = 120) {
    const radius = 54;
    const circumference = 2 * Math.PI * radius;
    const offset = circumference - (score / 100) * circumference;
    const color = scoreHexColor(score);
    const strokeWidth = 6;
    const bgColor = STATE.theme === 'dark' ? '#27272a' : '#e4e4e7';

    return `
    <div class="relative inline-flex items-center justify-center" style="width:${size}px;height:${size}px">
        <svg class="transform -rotate-90" width="${size}" height="${size}">
            <circle cx="${size/2}" cy="${size/2}" r="${radius}"
                    fill="none" stroke="${bgColor}" stroke-width="${strokeWidth}"/>
            <circle cx="${size/2}" cy="${size/2}" r="${radius}"
                    fill="none" stroke="${color}" stroke-width="${strokeWidth}"
                    stroke-dasharray="${circumference}"
                    stroke-dashoffset="${circumference}"
                    stroke-linecap="round" class="score-circle-arc"/>
        </svg>
        <div class="absolute inset-0 flex flex-col items-center justify-center">
            <span class="text-2xl font-bold" style="color:${color}">${score}</span>
            <span class="text-xs" style="color:var(--text-dim)">/100</span>
        </div>
    </div>`;
}

// ─── Skeleton Loaders ─────────────────────────────────────────────────────

function skeletonLoader(lines = 3, type = 'line') {
    let html = '<div class="animate-pulse space-y-3">';
    for (let i = 0; i < lines; i++) {
        const width = 60 + Math.random() * 40;
        if (type === 'circle') {
            html += `<div class="w-16 h-16 rounded-full mx-auto skeleton"></div>`;
        } else if (type === 'card') {
            html += `<div class="h-32 rounded-lg skeleton"></div>`;
        } else {
            html += `<div class="h-4 rounded skeleton" style="width:${width}%"></div>`;
        }
    }
    html += '</div>';
    return html;
}

// ─── Form Helpers ─────────────────────────────────────────────────────────

function collectFormData(formId) {
    const form = $(`#${formId}`);
    if (!form.length) return {};
    const data = {};
    form.find('input, select, textarea').each(function() {
        const input = $(this);
        const name = input.attr('name');
        if (!name) return;
        const type = input.attr('type');
        if (type === 'checkbox') {
            if (input.is(':checked')) {
                data[name] = data[name] || [];
                data[name].push(input.val());
            }
        } else if (type === 'radio') {
            if (input.is(':checked')) data[name] = input.val();
        } else {
            data[name] = input.val();
        }
    });
    return data;
}

function validateForm(formId, requiredFields = []) {
    let valid = true;
    const form = $(`#${formId}`);
    form.find('.field-error').remove();
    form.find('.input-error').removeClass('input-error');

    requiredFields.forEach(field => {
        const input = form.find(`[name="${field}"]`);
        if (!input.length) return;
        const value = input.val();
        if (!value || (typeof value === 'string' && !value.trim())) {
            valid = false;
            input.addClass('input-error');
            input.after('<p class="field-error mt-1 text-xs" style="color:#ef4444">This field is required</p>');
        }
    });
    return valid;
}

// ─── AJAX Helper ──────────────────────────────────────────────────────────

function ajaxPost(url, data, callbacks) {
    const isFormData = data instanceof FormData;

    if (callbacks.onLoading) callbacks.onLoading();

    $.ajax({
        url: url,
        method: 'POST',
        data: data,
        processData: !isFormData,
        contentType: isFormData ? false : 'application/json',
        timeout: 120000,
        success: function(response) {
            if (response && response.success) {
                if (callbacks.onSuccess) callbacks.onSuccess(response);
            } else {
                const msg = response?.error || 'Analysis failed. Please try again.';
                if (callbacks.onError) callbacks.onError(msg);
                else showError('error-container', msg);
            }
        },
        error: function(xhr, status, error) {
            let msg = 'Network error. Please try again.';
            try {
                const resp = xhr.responseJSON;
                if (resp?.error) msg = resp.error;
            } catch(e) {}
            if (callbacks.onError) callbacks.onError(msg);
            else showError('error-container', msg);
        }
    });
}

// ─── Clipboard ────────────────────────────────────────────────────────────

function copyToClipboard(text, successMessage) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(() => {
            if (successMessage) showToast(successMessage, 'success');
        });
    } else {
        const textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.style.position = 'fixed';
        textarea.style.opacity = '0';
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        if (successMessage) showToast(successMessage, 'success');
    }
}

// ─── Toast Notifications ──────────────────────────────────────────────────

function showToast(message, type = 'info', duration = 3000) {
    const c = type === 'success'
        ? ['rgba(74,222,128,0.1)', 'rgba(74,222,128,0.3)', '#4ade80']
        : type === 'error'
        ? ['rgba(239,68,68,0.1)', 'rgba(239,68,68,0.3)', '#f87171']
        : type === 'warning'
        ? ['rgba(251,191,36,0.1)', 'rgba(251,191,36,0.3)', '#fbbf24']
        : ['var(--bg-card)', 'var(--border-primary)', 'var(--text-primary)'];

    const toast = $(`
        <div class="fixed bottom-6 right-6 z-50 flex items-center gap-3 px-4 py-3 rounded-lg border shadow-lg animate-slide-up"
             style="background-color:${c[0]}; border-color:${c[1]}; color:${c[2]}">
            <span class="text-sm font-medium">${message}</span>
            <button onclick="$(this).parent().remove()" class="flex-shrink-0 p-0.5 rounded hover:opacity-70">
                <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"/>
                </svg>
            </button>
        </div>
    `);

    $('body').append(toast);
    setTimeout(() => { toast.fadeOut(300, () => toast.remove()); }, duration);
}

// ─── Document Ready ───────────────────────────────────────────────────────

$(document).ready(function() {
    // Theme toggle
    $('#theme-toggle').on('click', toggleTheme);

    // Global AJAX error handler
    $(document).ajaxError(function(event, xhr, settings, error) {
        console.error('AJAX Error:', error, xhr.responseText);
    });
});
