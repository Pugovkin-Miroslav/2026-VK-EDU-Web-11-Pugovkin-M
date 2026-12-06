const detail = document.querySelector('[data-question-detail]');
const page = detail.querySelector('[data-answer-page]');
const live = detail.querySelector('[data-live-answers]');
const count = detail.querySelector('[data-answer-count]');
const seen = new Set();

async function getJSON(url) {
    const response = await fetch(url);
    if (!response.ok) throw new Error('Не удалось получить обновление');
    return response.json();
}

async function showAnswer(id) {
    if (seen.has(id) || document.getElementById(`answer-${id}`)) return;
    if (detail.dataset.page !== '1') {
        seen.add(id);
        window.alert('На вопрос появился новый ответ.');
        return;
    }

    const url = new URL(detail.dataset.updateUrl, location.href);
    url.searchParams.set('answer_id', id);
    const update = await getJSON(url);
    page.innerHTML = update.page;
    count.textContent = update.count;
    for (const card of live.querySelectorAll('article')) {
        if (page.querySelector('#' + card.id)) card.remove();
    }
    if (update.preview) {
        live.insertAdjacentHTML('afterbegin', update.preview);
        const label = document.createElement('p');
        label.className = 'text-muted';
        label.textContent = 'Новый ответ';
        live.firstElementChild.prepend(label);
    }
    seen.add(id);
}

const endpoint = new URL('/connection/websocket', location.href);
endpoint.protocol = location.protocol === 'https:' ? 'wss:' : 'ws:';
const client = new Centrifuge(endpoint.href, {
    getToken: async () => (await getJSON(detail.dataset.tokenUrl)).token,
});
const subscription = client.newSubscription(detail.dataset.channel);
let pending = Promise.resolve();
subscription.on('publication', ({data}) => {
    pending = pending.then(() => showAnswer(data.answer_id)).catch(() => {
        window.alert('Появился новый ответ. Обновите страницу, чтобы его увидеть.');
    });
});
subscription.subscribe();
client.connect();
