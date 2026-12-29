document.querySelectorAll('.invite time').forEach(time => {
    time.textContent = new Date(time.dateTime).toLocaleString(document.documentElement.lang, {
        dateStyle: 'medium', timeStyle: 'short'
    });
});

document.querySelectorAll('form[data-confirm]').forEach(form => {
    form.addEventListener('submit', event => {
        if (!confirm(form.dataset.confirm)) {
            event.preventDefault();
            event.stopImmediatePropagation();
        }
    });
});

document.querySelectorAll('.configuration-form').forEach(form => {
    const panel = form.nextElementSibling;
    const link = panel.querySelector('a');

    form.addEventListener('submit', async event => {
        event.preventDefault();
        const button = form.querySelector('button');
        button.disabled = true;
        try {
            const response = await fetch(form.action, {method: 'POST', body: new FormData(form)});
            if (!response.headers.get('Content-Type')?.startsWith('application/json')) {
                // The login expired: the page asks for it again
                location.reload();
                return;
            }
            const data = await response.json();
            if (!response.ok) {
                alert(data.error);
                location.reload();
                return;
            }
            panel.querySelector('img').src = 'data:image/png;base64,' + data.qrcode;
            URL.revokeObjectURL(link.href);
            link.href = URL.createObjectURL(new Blob([data.configuration], {type: 'application/octet-stream'}));
            link.download = data.file_name;
            panel.hidden = false;
            panel.scrollIntoView({block: 'nearest'});
            // The server does not have it anymore when it is shown only once
            form.hidden = 'confirm' in form.dataset;
        } catch {
            location.reload();
        }
        button.disabled = false;
    });
});

document.querySelector('#renewForm[data-submit-now]')?.requestSubmit();
