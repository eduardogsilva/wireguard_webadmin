document.querySelectorAll('.traffic-history').forEach(root => {
    const modal = root.closest('.modal');
    const details = root.closest('details');
    const kind = root.dataset.kind;
    const periods = root.querySelectorAll('[data-period]');
    const requestedPeriod = new URLSearchParams(location.search).get('period');
    const labels = root.dataset;
    const interactive = root.querySelector('.history-interactive');
    const canvas = root.querySelector('canvas');
    const image = root.querySelector('.history-image');
    const message = root.querySelector('.history-message');
    const summary = root.querySelectorAll('.history-summary > div');
    const locale = document.documentElement.lang;
    const amount = new Intl.NumberFormat(locale, {maximumFractionDigits: 2});
    const dateTime = new Intl.DateTimeFormat(locale, {dateStyle: 'short', timeStyle: 'short'});
    // Pages with their own address only have the interactive chart
    let mode = !labels.url && document.cookie.split('; ').includes('peerGraph=rrd') ? 'rrd' : 'chart';
    let period = Array.from(periods).find(button => button.dataset.period === requestedPeriod)?.dataset.period || '6h';
    let controller;
    let history;
    let chart;

    function formatBytes(value) {
        if (value === null) return '-';
        const units = ['B', 'KiB', 'MiB', 'GiB', 'TiB', 'PiB'];
        const index = Math.min(units.length - 1, Math.floor(Math.log(Math.max(1, value)) / Math.log(1024)));
        return amount.format(value / 1024 ** index) + ' ' + units[index];
    }

    function renderChart() {
        const {samples, step, has_status: hasStatus} = history;
        interactive.classList.toggle('show-status', hasStatus);
        interactive.hidden = false;
        const style = getComputedStyle(root);
        const color = name => style.getPropertyValue('--' + name).trim();
        const gap = color('gap');
        const offline = color('offline');
        const online = color('online');
        const tickDate = new Intl.DateTimeFormat(locale, period.endsWith('h') || period === '1d'
            ? {hour: '2-digit', minute: '2-digit'}
            : {day: 'numeric', month: 'short'});
        const dates = samples.map(row => new Date(row[0] * 1000));
        const unit = step < 3600 ? 'minute' : step < 86400 ? 'hour' : 'day';
        const duration = step / {minute: 60, hour: 3600, day: 86400}[unit];
        root.querySelector('.history-step').textContent = new Intl.NumberFormat(locale, {style: 'unit', unit}).format(duration);
        const datasets = Array.from(summary, (element, index) => {
            const data = samples.map(row => row[index + 1]);
            const known = data.filter(value => value !== null);
            const total = known.length ? known.reduce((sum, rate) => sum + rate * step, 0) : null;
            element.querySelector('strong').textContent = formatBytes(total);
            const stroke = color(index ? 'upload' : 'download');
            let fill;
            let plotHeight;
            return {
                label: element.querySelector('span').textContent.trim(),
                data, borderColor: stroke, borderWidth: 2, fill: true, spanGaps: false, tension: 0,
                backgroundColor(context) {
                    const {ctx, chartArea} = context.chart;
                    if (!chartArea) return 'transparent';
                    if (fill && plotHeight === chartArea.height) return fill;
                    plotHeight = chartArea.height;
                    fill = ctx.createLinearGradient(0, chartArea.top, 0, chartArea.bottom);
                    fill.addColorStop(0, stroke + '35');
                    fill.addColorStop(1, stroke + '03');
                    return fill;
                },
                pointRadius: context => {
                    const i = context.dataIndex;
                    return data[i - 1] == null && data[i + 1] == null ? 2 : 0;
                },
                pointHoverRadius: 3
            };
        });
        datasets.push({data: samples.map(() => 0), pointRadius: 0, pointHoverRadius: 0, showLine: false});
        const timeline = {
            id: 'trafficTimeline',
            beforeDatasetsDraw({ctx, chartArea, height}) {
                const width = chartArea.width / samples.length;
                ctx.save();
                samples.forEach(([, tx, rx, state], index) => {
                    const x = chartArea.left + width * index;
                    if (tx === null || rx === null) {
                        ctx.fillStyle = gap;
                        ctx.fillRect(x, chartArea.top, width, chartArea.height);
                    }
                    if (hasStatus) {
                        ctx.fillStyle = state === null ? gap : offline;
                        ctx.fillRect(x, height - 9, width + .15, 6);
                        if (state > 0) {
                            ctx.globalAlpha = state;
                            ctx.fillStyle = online;
                            ctx.fillRect(x, height - 9, width + .15, 6);
                            ctx.globalAlpha = 1;
                        }
                    }
                });
                ctx.restore();
            },
            afterDatasetsDraw({ctx, chartArea, tooltip}) {
                const point = tooltip?.getActiveElements()[0];
                if (!point) return;
                ctx.save();
                ctx.fillStyle = color('bs-secondary-color');
                ctx.fillRect(point.element.x, chartArea.top, 1, chartArea.height);
                ctx.restore();
            }
        };
        chart?.destroy();
        chart = new Chart(canvas, {
            type: 'line',
            data: {labels: dates.map(date => tickDate.format(date)), datasets},
            plugins: [timeline],
            options: {
                animation: false,
                maintainAspectRatio: false,
                layout: {padding: {bottom: hasStatus ? 18 : 0}},
                interaction: {mode: 'index', intersect: false, axis: 'x'},
                scales: {
                    x: {
                        offset: true, grid: {display: false}, border: {display: false},
                        ticks: {color: color('bs-secondary-color'), maxRotation: 0, maxTicksLimit: canvas.parentElement.clientWidth < 480 ? 4 : 7}
                    },
                    y: {
                        beginAtZero: true, border: {display: false}, grid: {color: color('line')},
                        ticks: {color: color('bs-secondary-color'), maxTicksLimit: 5, callback: value => formatBytes(value) + '/s'}
                    }
                },
                plugins: {
                    legend: {display: false},
                    tooltip: {
                        displayColors: false, padding: 12, backgroundColor: '#101e34', bodySpacing: 6,
                        callbacks: {
                            title: items => dateTime.format(dates[items[0].dataIndex]),
                            label: item => {
                                if (item.datasetIndex === 2) return '';
                                return item.dataset.label + ': ' + formatBytes(item.raw) + '/s';
                            },
                            afterBody: items => {
                                const [, tx, rx, state] = samples[items[0].dataIndex];
                                const lines = [];
                                if (tx === null || rx === null) lines.push(labels.missing);
                                if (hasStatus) lines.push(labels.status + ': ' + (state === null ? labels.missing : amount.format(state * 100) + '%'));
                                return lines;
                            }
                        }
                    }
                }
            }
        });
    }

    function clearHistory() {
        controller?.abort();
        chart?.destroy();
        chart = null;
        history = null;
        interactive.hidden = true;
        image.hidden = true;
        image.replaceChildren();
    }

    async function loadHistory() {
        clearHistory();
        controller = new AbortController();
        const {signal} = controller;
        const uuid = modal ? $(modal).data('peer-uuid') : root.dataset.uuid;
        root.querySelectorAll('[data-mode]').forEach(button => button.setAttribute('aria-pressed', button.dataset.mode === mode));
        periods.forEach(button => button.setAttribute('aria-pressed', button.dataset.period === period));
        message.textContent = labels.loading;
        if (mode === 'rrd') {
            const graph = new Image();
            graph.alt = labels.empty;
            graph.onload = () => {
                if (signal.aborted) return;
                message.textContent = '';
                image.hidden = false;
            };
            graph.onerror = () => {
                if (!signal.aborted) message.textContent = labels.empty;
            };
            const dark = document.documentElement.dataset.bsTheme === 'dark';
            graph.src = '/rrd/graph/?' + new URLSearchParams({[kind]: uuid, period, dark: dark ? '1' : '0'});
            image.appendChild(graph);
            return;
        }
        try {
            const path = kind === 'instance' ? 'instance/' + uuid : uuid;
            const response = await fetch((labels.url || '/rrd/history/' + path + '/') + '?period=' + period, {signal});
            if (response.redirected) {
                // The login expired: the page asks for it again
                location.reload();
                return;
            }
            if (!response.ok) throw new Error('HTTP ' + response.status);
            const data = await response.json();
            if (signal.aborted) return;
            if (!data.samples.some(([, tx, rx, state]) => tx !== null || rx !== null || state !== null)) {
                message.textContent = labels.empty;
                return;
            }
            message.textContent = '';
            history = data;
            renderChart();
        } catch (error) {
            if (signal.aborted) return;
            interactive.hidden = true;
            message.textContent = labels.error;
            console.error('Error loading traffic history:', error);
        }
    }

    root.querySelectorAll('[data-period], [data-mode]').forEach(button => {
        button.addEventListener('click', () => {
            if (button.dataset.mode) {
                mode = button.dataset.mode;
                document.cookie = 'peerGraph=' + mode + '; Max-Age=31536000; Path=/; SameSite=Lax';
            } else {
                period = button.dataset.period;
            }
            if (kind === 'instance') {
                const url = new URL(location.href);
                url.searchParams.set('period', period);
                window.history.replaceState(null, '', url);
                document.dispatchEvent(new CustomEvent('instanceHistoryChange', {detail: {mode, period}}));
            } else {
                loadHistory();
            }
        });
    });
    if (kind === 'instance') {
        document.addEventListener('instanceHistoryChange', event => {
            mode = event.detail.mode;
            period = event.detail.period;
            loadHistory();
        });
    }
    if (modal) {
        modal.addEventListener('shown.bs.modal', () => {
            period = '6h';
            loadHistory();
        });
        modal.addEventListener('hidden.bs.modal', clearHistory);
    } else if (details) {
        details.addEventListener('toggle', () => details.open ? loadHistory() : clearHistory());
    } else {
        loadHistory();
    }
    new MutationObserver(() => {
        if (history) renderChart();
    }).observe(document.documentElement, {attributes: true, attributeFilter: ['data-bs-theme']});
});
