document.getElementById('darkModeToggle')?.addEventListener('click', function (event) {
    event.preventDefault();
    const theme = document.documentElement.dataset.bsTheme === 'dark' ? 'light' : 'dark';
    document.cookie = 'darkMode=' + theme + ';path=/;max-age=31536000';
    applyTheme();
});

document.getElementById('toggleSidebar')?.addEventListener('click', function () {
    const compact = document.body.classList.toggle('compact');
    this.setAttribute('aria-expanded', String(!compact));
    document.cookie = 'sidebarState=' + (compact ? 'collapsed' : 'opened') + ';path=/;max-age=604800';
});

function showNotification(message, level) {
    const template = document.getElementById('notification');
    const toast = template.content.firstElementChild.cloneNode(true);
    const parts = message.split('|');
    const title = parts.length > 1 ? parts.shift().trim() : '';
    const colors = {error: 'danger', warning: 'warning', success: 'success', info: 'info', debug: 'secondary'};
    const color = colors[level] || 'info';
    toast.querySelector('.toast-header').classList.add('text-bg-' + color);
    toast.querySelector('strong').textContent = title || template.dataset[level] || template.dataset.default;
    toast.querySelector('.toast-body').textContent = parts.join('|');
    document.getElementById('notifications').append(toast);
    toast.addEventListener('hidden.bs.toast', () => toast.remove());
    new bootstrap.Toast(toast, {delay: 10000}).show();
}
