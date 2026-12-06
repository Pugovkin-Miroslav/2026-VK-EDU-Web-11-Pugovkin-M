const input = document.getElementById('question-search');
const results = document.getElementById('search-results');
const field = input.parentElement;
let timer;
let revision = 0;

function closeResults() {
    clearTimeout(timer);
    revision++;
    results.hidden = true;
    results.replaceChildren();
}

async function showSuggestions(query, requestRevision) {
    const url = new URL(input.dataset.url, location.href);
    url.searchParams.set('q', query);
    const response = await fetch(url);
    if (!response.ok) return;
    const { suggestions } = await response.json();
    if (revision !== requestRevision) return;

    for (const suggestion of suggestions) {
        const link = document.createElement('a');
        link.className = 'list-group-item list-group-item-action';
        link.href = suggestion.url;
        link.textContent = suggestion.title;
        results.append(link);
    }
    results.hidden = suggestions.length === 0;
}

input.addEventListener('input', () => {
    closeResults();
    const query = input.value.trim();
    if (query) {
        const requestRevision = revision;
        timer = setTimeout(() => {
            showSuggestions(query, requestRevision).catch(error => console.warn('Ошибка поиска', error));
        }, 300);
    }
});

field.addEventListener('focusout', event => {
    if (!field.contains(event.relatedTarget)) closeResults();
});
field.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
        input.focus();
        closeResults();
    }
});
