// Gruha Alankara — Main JS

// Auto-dismiss flash messages after 4s
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.flash').forEach(el => {
        setTimeout(() => el.remove(), 4000);
    });

    // Smooth confirm dialogs for delete buttons
    document.querySelectorAll('[data-confirm]').forEach(btn => {
        btn.addEventListener('click', e => {
            if (!confirm(btn.dataset.confirm)) e.preventDefault();
        });
    });
});

// CSRF token helper for fetch calls
function getCsrfToken() {
    return document.querySelector('meta[name="csrf-token"]')?.content ||
           document.querySelector('[name="csrf_token"]')?.value || '';
}

// Format INR currency
function formatINR(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency', currency: 'INR',
        maximumFractionDigits: 0
    }).format(amount);
}
