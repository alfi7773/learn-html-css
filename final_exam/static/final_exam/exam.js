const form = document.querySelector('#exam-form');
const clock = document.querySelector('#exam-clock');
const status = document.querySelector('#exam-save');
const warnings = document.querySelector('#exam-warnings');
const deadline = Date.now() + Number(form.dataset.remaining);
let queue = Promise.resolve();
let hiddenEvent = null;
let finishing = false;
function transmit(data) {
    return fetch(location.href, {method: 'POST', body: data, keepalive: true})
        .then(response => { if (!response.ok) throw Error(); return response.json(); });
}
function save() {
    const data = new FormData(form);
    data.set('action', 'save');
    queue = queue.then(() => transmit(data)).then(result => {
        status.textContent = result.saved ? 'Ответы сохранены.' : 'Попытка завершена.';
    }).catch(() => { status.textContent = 'Не удалось сохранить ответы. Проверьте связь.'; });
}
form.addEventListener('change', save);
document.addEventListener('visibilitychange', () => {
    if (!document.hidden) { hiddenEvent = null; return; }
    if (finishing || hiddenEvent || Date.now() >= deadline) return;
    hiddenEvent = crypto.randomUUID();
    const data = new FormData();
    data.set('csrfmiddlewaretoken', form.elements.csrfmiddlewaretoken.value);
    data.set('action', 'warning');
    data.set('event', hiddenEvent);
    queue = queue.then(() => transmit(data)).then(result => {
        if (typeof result.count === 'number') warnings.textContent = `Страница была скрыта. Предупреждений: ${result.count}.`;
    }).catch(() => { warnings.textContent = 'Страница была скрыта, но запись не подтверждена.'; });
});
function submit() {
    if (finishing) return;
    finishing = true;
    const input = document.createElement('input');
    input.type = 'hidden'; input.name = 'action'; input.value = 'finish';
    form.append(input);
    queue.then(() => HTMLFormElement.prototype.submit.call(form));
}
form.addEventListener('submit', event => { event.preventDefault(); submit(); });
function tick() {
    const seconds = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
    clock.textContent = `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`;
    if (seconds === 0) submit();
}
tick(); setInterval(tick, 250);
