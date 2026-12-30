// Solves the proof of work of the login forms. The form waits for it when it is sent before the solution is ready.
(function () {
    // The server refuses solutions of challenges created more than 10 minutes ago
    const SOLUTION_MAX_AGE = 8 * 60 * 1000;
    const panel = document.getElementById('login-challenge');
    const status = panel.querySelector('[role="status"]');
    const retryButton = panel.querySelector('[data-action="retry"]');
    const copyButton = panel.querySelector('[data-action="copy"]');
    const solvesOnLoad = document.querySelector('form[data-login-challenge="onload"]');
    let solution = '';
    let solvedAt = 0;
    let startedAt = 0;
    let waiting = null;
    let loaded = false;
    let workers = [];
    // Technical message of the browser or of the widget, only included in the copied details
    let errorDetail = '';

    const widget = document.createElement('altcha-widget');
    widget.setAttribute('challengeurl', panel.dataset.url);
    widget.setAttribute('workerurl', panel.dataset.worker);
    widget.setAttribute('aria-hidden', 'true');
    widget.hidden = true;

    function setState(state) {
        panel.dataset.state = state;
        status.textContent = panel.dataset[state];
        retryButton.hidden = state !== 'failed';
    }

    // The text comes from the data attribute of the step with the name of the result
    function setStep(name, state, {result = state, values = {}} = {}) {
        const step = panel.querySelector(`[data-step="${name}"]`);
        step.dataset.state = state;
        const text = step.dataset[result] || '-';
        step.querySelector('dd').textContent = text.replace(/{(\w+)}/g, (match, key) => values[key]);
    }

    function hasFailed() {
        return panel.dataset.state === 'failed';
    }

    function fail(step, result = 'failed', values = {}) {
        if (hasFailed()) return;
        setStep(step, 'failed', {result, values});
        setState('failed');
        setWaiting(null);
        panel.hidden = false;
        panel.open = true;
    }

    function isReady() {
        return solution && Date.now() - solvedAt < SOLUTION_MAX_AGE;
    }

    function startChallenge() {
        solution = '';
        errorDetail = '';
        workers = [];
        panel.hidden = false;
        setState('running');
        setStep('challenge', 'running');
        setStep('calculation', 'pending');
        widget.reset();
        widget.verify();
    }

    async function fetchChallenge(url, options) {
        const requestedAt = performance.now();
        let response;
        try {
            response = await fetch(url, options);
        } catch (error) {
            errorDetail = String(error);
            fail('challenge', 'unreachable');
            throw error;
        }
        if (!response.ok) {
            fail('challenge', 'refused', {status: response.status});
        } else if (!(response.headers.get('Content-Type') || '').includes('application/json')) {
            // For example, the login page of a proxy
            fail('challenge', 'unexpected');
        } else {
            setStep('challenge', 'ok', {values: {time: Math.round(performance.now() - requestedAt)}});
            setStep('calculation', 'running');
            startedAt = performance.now();
        }
        return response;
    }

    // The widget waits forever for a worker that could not be loaded
    function watchWorkers() {
        const createWorker = globalThis.altchaCreateWorker;
        globalThis.altchaCreateWorker = url => {
            const worker = createWorker(url);
            workers.push(worker);
            worker.addEventListener('error', event => {
                if (!workers.includes(worker)) return;
                errorDetail = event.message || 'The worker could not be loaded';
                workers.forEach(item => item.terminate());
                fail('calculation');
            });
            return worker;
        };
    }

    function setWaiting(form, submitter) {
        if (waiting) {
            waiting.button.disabled = false;
            waiting.button.innerHTML = waiting.content;
        }
        waiting = null;
        if (!form) return;
        const button = submitter || form.querySelector('[type="submit"]');
        waiting = {form, button, content: button.innerHTML};
        button.disabled = true;
        button.innerHTML = '<span class="spinner-border spinner-border-sm" aria-hidden="true"></span> ';
        button.append(panel.dataset.running);
    }

    // The address goes without its parameters, because the one of an invite has its token
    function getDetails() {
        const steps = [...panel.querySelectorAll('dl > div')].map(step => {
            const text = step.querySelector('dd').textContent.trim();
            return `${step.querySelector('dt').textContent}: ${text}`;
        });
        return [
            status.textContent, ...steps, errorDetail && `Error: ${errorDetail}`,
            `URL: ${location.origin}${location.pathname}`, `Browser: ${navigator.userAgent}`,
            `Date: ${new Date().toISOString()}`
        ].filter(Boolean).join('\n');
    }

    async function copyText(text) {
        // Browsers only offer navigator.clipboard in HTTPS pages
        if (navigator.clipboard) return navigator.clipboard.writeText(text);
        const field = document.createElement('textarea');
        field.value = text;
        panel.append(field);
        field.select();
        const copied = document.execCommand('copy');
        field.remove();
        if (!copied) throw new Error('Copy refused');
    }

    copyButton.addEventListener('click', async () => {
        const details = getDetails();
        const label = copyButton.textContent;
        try {
            await copyText(details);
        } catch {
            window.prompt(label, details);
            return;
        }
        copyButton.textContent = panel.dataset.copied;
        copyButton.disabled = true;
        setTimeout(() => {
            copyButton.textContent = label;
            copyButton.disabled = false;
        }, 2000);
    });

    retryButton.addEventListener('click', () => {
        if (loaded) startChallenge();
        else location.assign(location.href);
    });

    // The methods of the widget only exist after this event
    widget.addEventListener('load', () => {
        loaded = true;
        widget.configure({customfetch: fetchChallenge});
        if (waiting || solvesOnLoad) startChallenge();
    });

    widget.addEventListener('statechange', event => {
        const {state, payload} = event.detail;
        if (state === 'verified') {
            solution = payload;
            solvedAt = Date.now();
            setStep('calculation', 'ok', {values: {time: ((performance.now() - startedAt) / 1000).toFixed(1)}});
            setState('ok');
            if (waiting) {
                const form = waiting.form;
                setWaiting(null);
                form.requestSubmit();
            }
        } else if (state === 'error') {
            fail('calculation');
        }
    });

    document.querySelectorAll('form[data-login-challenge]').forEach(form => {
        form.addEventListener('submit', event => {
            if (isReady()) {
                form.elements.altcha.value = solution;
                return;
            }
            event.preventDefault();
            if (!customElements.get('altcha-widget')) {
                panel.open = true;
                return;
            }
            setWaiting(form, event.submitter);
            if (loaded && (hasFailed() || widget.getState() !== 'verifying')) startChallenge();
        });
    });

    // A page restored by the back button still has the solution that was already used
    window.addEventListener('pageshow', event => {
        if (event.persisted && loaded) {
            setWaiting(null);
            startChallenge();
        }
    });

    copyButton.hidden = false;
    setStep('cookies', navigator.cookieEnabled ? 'ok' : 'failed');
    if (customElements.get('altcha-widget')) {
        setStep('files', 'ok');
        setState(solvesOnLoad ? 'running' : 'idle');
        panel.hidden = !solvesOnLoad;
        watchWorkers();
        document.body.append(widget);
    } else {
        fail('files');
    }
})();
