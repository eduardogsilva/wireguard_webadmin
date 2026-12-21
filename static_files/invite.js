const expiration = document.querySelector('.invite time');
expiration.textContent = new Date(expiration.dateTime).toLocaleString(document.documentElement.lang, {
    dateStyle: 'medium', timeStyle: 'short'
});

const form = document.getElementById('configForm');
if (form) {
    const panel = document.getElementById('qrCodeContainer');
    const image = panel.querySelector('img');
    const message = panel.querySelector('[role="status"]');
    const qrButton = document.getElementById('viewQrButton');
    let request;

    function closeQrCode() {
        request?.abort();
        panel.hidden = true;
        image.hidden = true;
        if (image.src) URL.revokeObjectURL(image.src);
        image.removeAttribute('src');
    }

    async function showQrCode(link) {
        closeQrCode();
        request = new AbortController();
        const {signal} = request;
        const data = new FormData(form);
        data.set('format', 'qrcode');
        panel.querySelector('strong').textContent = link.textContent.trim();
        message.textContent = message.dataset.loading;
        panel.hidden = false;
        try {
            const response = await fetch(form.action, {method: 'POST', body: data, signal});
            if (!response.ok || response.headers.get('Content-Type') !== 'image/png') throw new Error();
            const blob = await response.blob();
            if (signal.aborted) return;
            image.src = URL.createObjectURL(blob);
            await image.decode();
            if (signal.aborted) return;
            image.hidden = false;
            message.textContent = '';
            panel.scrollIntoView({block: 'nearest'});
        } catch {
            if (!signal.aborted) message.textContent = message.dataset.error;
        }
    }

    panel.querySelector('button').addEventListener('click', () => {
        closeQrCode();
        qrButton.focus();
    });
    form.querySelectorAll('[data-config]').forEach(link => {
        link.addEventListener('click', event => {
            event.preventDefault();
            form.elements.worker.value = link.dataset.worker;
            if (link.dataset.config === 'qrcode') {
                showQrCode(link);
            } else if (!qrButton.disabled || confirm(form.dataset.warning)) {
                form.requestSubmit();
            }
        });
    });
    setTimeout(() => location.replace(location.href), 300000);
}
