// Optional: auto-focus first input
document.addEventListener('DOMContentLoaded', function() {
    const firstInput = document.querySelector('form input, form select, form textarea');
    if (firstInput) firstInput.focus();
});

