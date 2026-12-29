function setupIconPicker(picker) {
    const preview = picker.querySelector('.icon-picker-preview');
    const automatic = picker.querySelector('.icon-picker-auto input');
    const search = picker.querySelector('input[type="search"]');
    const catalog = picker.querySelector('.icon-picker-catalog');
    const defaultIcon = catalog.querySelector('input[value="' + automatic.dataset.icon + '"]');
    const groups = Array.from(catalog.querySelectorAll('section'), section => {
        const category = section.querySelector('h3').textContent;
        const icons = Array.from(section.querySelectorAll('label'), label => {
            const input = label.querySelector('input');
            const terms = [category, input.getAttribute('aria-label'), input.value, label.dataset.keywords];
            return {label, keywords: terms.map(normalize).join(' ')};
        });
        return {section, icons};
    });
    let tooltip;
    let tooltipTimer;

    function updatePreview() {
        const selected = picker.querySelector('input:checked') || automatic;
        const icon = selected.value ? selected : defaultIcon;
        preview.querySelector('i').className = 'ti ti-' + icon.value;
        preview.querySelector('span').textContent = icon.getAttribute('aria-label');
    }

    function normalize(value) {
        return value.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/-/g, '');
    }

    function hideTooltip() {
        clearTimeout(tooltipTimer);
        tooltip?.dispose();
        tooltip = null;
    }

    function showTooltip(label, temporary = false) {
        hideTooltip();
        tooltip = new bootstrap.Tooltip(label, {
            title: label.querySelector('input').getAttribute('aria-label'),
            trigger: 'manual',
            placement: 'top',
            animation: false,
            container: document.body
        });
        tooltip.show();
        if (temporary) tooltipTimer = setTimeout(hideTooltip, 1600);
    }

    function filterIcons() {
        hideTooltip();
        const terms = search.value.trim().split(/\s+/).map(normalize);
        for (const {section, icons} of groups) {
            for (const {label, keywords} of icons) {
                label.hidden = !terms.every(term => keywords.includes(term));
            }
            section.hidden = icons.every(icon => icon.label.hidden);
        }
        catalog.querySelector('[role="status"]').hidden = groups.some(group => !group.section.hidden);
        catalog.scrollTop = 0;
    }

    $(catalog).on('pointerenter', 'label', function (event) {
        if (event.pointerType !== 'touch') showTooltip(this);
    }).on('pointerleave', 'label', function (event) {
        if (event.pointerType !== 'touch') hideTooltip();
    }).on('pointerup', 'label', function (event) {
        if (event.pointerType === 'touch') showTooltip(this, true);
    }).on('focusin', 'input', function () {
        if (this.matches(':focus-visible')) showTooltip(this.closest('label'));
    }).on('focusout scroll', hideTooltip);

    document.addEventListener('keydown', event => {
        if (event.key !== 'Escape' || !tooltip) return;
        event.preventDefault();
        hideTooltip();
    });
    picker.addEventListener('change', updatePreview);
    search.addEventListener('input', filterIcons);
    search.addEventListener('keydown', event => {
        if (event.key !== 'Enter') return;
        event.preventDefault();
        const matches = catalog.querySelectorAll('label:not([hidden]) input');
        if (matches.length === 1) matches[0].click();
    });
    updatePreview();
}

document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.icon-picker').forEach(setupIconPicker);
});
