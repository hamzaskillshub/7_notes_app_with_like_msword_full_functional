function filterNotes() {
    const searchValue = document.getElementById('search').value.toLowerCase();
    const categorySelect = document.getElementById('category');
    const tagSelect = document.getElementById('tag');

    const selectedCategory = categorySelect.value;
    const selectedTag = tagSelect.value;

    const notes = document.querySelectorAll('.note-item');

    notes.forEach(note => {
        const title = note.getAttribute('data-title');
        const content = note.getAttribute('data-content');
        const noteCategory = note.getAttribute('data-category');
        const noteTags = note.getAttribute('data-tags').split(' ').map(t => t.trim());

        // Search match
        const matchesSearch = title.includes(searchValue) || content.includes(searchValue);

        // Category match
        const matchesCategory = !selectedCategory || noteCategory === selectedCategory;

        // Tag match
        const matchesTag = !selectedTag || noteTags.includes(selectedTag);

        if (matchesSearch && matchesCategory && matchesTag) {
            note.style.display = '';
        } else {
            note.style.display = 'none';
        }
    });
}

// Trigger filtering when category or tag changes
document.getElementById('category').addEventListener('change', filterNotes);
document.getElementById('tag').addEventListener('change', filterNotes);
