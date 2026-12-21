(() => {
    const modal = document.getElementById('updateModal');
    const list = modal.querySelector('.update-list');
    const loading = modal.querySelector('[role="status"]');
    const error = modal.querySelector('[role="alert"]');
    const template = modal.querySelector('template');
    const date = new Intl.DateTimeFormat(document.documentElement.lang, {dateStyle: 'medium'});
    let request;

    function releaseEntry(update, index) {
        const entry = template.content.firstElementChild.cloneNode(true);
        entry.open = index === 0;
        entry.querySelector('strong span').textContent = update.version;
        entry.querySelector('.badge').hidden = !update.security_update;
        const time = entry.querySelector('time');
        time.dateTime = update.release_date;
        time.textContent = date.format(new Date(update.release_date));
        const notes = entry.querySelector('.release-notes');
        for (const line of update.release_notes.split(/\r?\n/)) {
            if (!line.trim()) continue;
            if (line.startsWith('- ')) {
                if (notes.lastElementChild?.tagName !== 'UL') notes.append(document.createElement('ul'));
                const item = document.createElement('li');
                item.textContent = line.slice(2);
                notes.lastElementChild.append(item);
            } else {
                const paragraph = document.createElement('p');
                paragraph.textContent = line;
                notes.append(paragraph);
            }
        }
        return entry;
    }

    async function loadUpdates() {
        if (list.childElementCount) return;
        request = new AbortController();
        const {signal} = request;
        const timeout = setTimeout(() => request.abort(), 12000);
        loading.hidden = false;
        error.hidden = true;
        try {
            const response = await fetch(modal.dataset.url, {signal});
            if (!response.ok) throw new Error();
            const {updates} = await response.json();
            if (!Array.isArray(updates) || !updates.length) throw new Error();
            updates.sort((a, b) => new Date(b.release_date) - new Date(a.release_date));
            list.replaceChildren(...updates.map(releaseEntry));
        } catch {
            error.hidden = false;
        } finally {
            clearTimeout(timeout);
            loading.hidden = true;
        }
    }

    modal.addEventListener('show.bs.modal', loadUpdates);
    modal.addEventListener('hidden.bs.modal', () => request?.abort());
    error.querySelector('button').addEventListener('click', loadUpdates);
})();
