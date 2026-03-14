// Optional: confirm deletion with JS prompt (extra safety)
document.querySelector('form').addEventListener('submit', function(e) {
    if(!confirm('This action is irreversible. Are you sure?')) {
        e.preventDefault();
    }
});