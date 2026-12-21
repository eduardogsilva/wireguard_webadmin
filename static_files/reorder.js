function enableReorder(list, form, field, feedback) {
    let drag;
    let saving = false;
    let frame;
    const visibleItems = () => Array.from(list.children).filter(item => !item.hidden);

    function place(item, reference) {
        const animate = !matchMedia('(prefers-reduced-motion: reduce)').matches;
        const positions = new Map();
        if (animate) {
            for (const row of visibleItems()) {
                const rect = row.getBoundingClientRect();
                if (rect.bottom > 0 && rect.top < innerHeight) positions.set(row, rect);
            }
        }
        list.insertBefore(item, reference);
        for (const [row, previous] of positions) {
            const current = row.getBoundingClientRect();
            const x = previous.left - current.left;
            const y = previous.top - current.top;
            if (x || y) row.animate([{transform: 'translate(' + x + 'px,' + y + 'px)'}, {transform: 'none'}],
                {duration: 190, easing: 'ease-out'});
        }
    }

    async function move(item, target, position, keyboard = false) {
        if (saving || !target || item === target || item.hidden || target.hidden) return;
        const items = visibleItems();
        const offset = position === 'before' ? -1 : 1;
        if (items[items.indexOf(target) + offset] === item) return;
        const reference = position === 'before' ? target : target.nextElementSibling;
        const original = item.nextElementSibling;

        const data = new FormData(form);
        data.set(field, item.dataset.uuid);
        data.set('target', target.dataset.uuid);
        data.set('position', position);
        saving = true;
        feedback.textContent = '';
        list.setAttribute('aria-busy', 'true');
        place(item, reference);
        item.classList.add('reorder-saving');
        try {
            const response = await fetch(form.action, {method: 'POST', body: data, redirect: 'error'});
            if (response.status !== 204) throw new Error();
            feedback.textContent = feedback.dataset.saved;
        } catch {
            place(item, original);
            showNotification(feedback.dataset.error, 'error');
        } finally {
            saving = false;
            item.classList.remove('reorder-saving');
            list.removeAttribute('aria-busy');
            if (keyboard) {
                item.querySelector('.reorder-handle').focus({preventScroll: true});
                item.scrollIntoView({block: 'nearest'});
            }
        }
    }

    function step(control, direction) {
        const item = control.closest('[data-uuid]');
        const items = visibleItems();
        const index = items.indexOf(item);
        const up = direction === 'up';
        move(item, items[index + (up ? -1 : 1)], up ? 'before' : 'after', true);
    }

    list.addEventListener('click', event => {
        const control = event.target.closest('[data-move]');
        if (control) step(control, control.dataset.move);
    });
    list.addEventListener('keydown', event => {
        const handle = event.target.closest('.reorder-handle');
        if (!handle || drag || !['ArrowUp', 'ArrowDown'].includes(event.key)) return;
        event.preventDefault();
        step(handle, event.key === 'ArrowUp' ? 'up' : 'down');
    });

    function markTarget() {
        const {x, y, item} = drag;
        const bounds = list.getBoundingClientRect();
        let target = document.elementFromPoint(x, y)?.closest('[data-uuid]');
        if (target?.parentElement !== list) target = null;
        if (!target && x >= bounds.left - 12 && x <= bounds.right + 12 &&
            y >= bounds.top - 12 && y <= bounds.bottom + 12) {
            let distance = Infinity;
            for (const row of visibleItems()) {
                const rect = row.getBoundingClientRect();
                const dx = Math.max(rect.left - x, x - rect.right, 0);
                const dy = Math.max(rect.top - y, y - rect.bottom, 0);
                if (dx * dx + dy * dy < distance) {
                    distance = dx * dx + dy * dy;
                    target = row;
                }
            }
        }
        if (target === item || target?.hidden) target = null;
        if (drag.target && drag.target !== target) drag.target.removeAttribute('data-drop');
        drag.target = target;
        if (!target) return;
        const rect = target.getBoundingClientRect();
        const across = rect.width < bounds.width * .75;
        const before = across ? x < rect.left + rect.width / 2 : y < rect.top + rect.height / 2;
        drag.position = before ? 'before' : 'after';
        target.dataset.drop = across ? (before ? 'left' : 'right') : (before ? 'top' : 'bottom');
    }

    function draw() {
        const {x, y, preview} = drag;
        const speed = Math.max(0, y - innerHeight + 60) - Math.max(0, 60 - y);
        if (speed) window.scrollBy(0, Math.max(-18, Math.min(18, speed / 3)));
        preview.style.left = Math.min(x + 12, innerWidth - preview.offsetWidth - 8) + 'px';
        preview.style.top = (y > 64 ? y - 54 : y + 16) + 'px';
        markTarget();
        frame = speed ? requestAnimationFrame(draw) : null;
    }

    function finish(commit) {
        if (!drag) return;
        cancelAnimationFrame(frame);
        frame = null;
        const {item, handle, id, target, position, preview} = drag;
        drag = null;
        if (handle.hasPointerCapture(id)) handle.releasePointerCapture(id);
        preview?.remove();
        target?.removeAttribute('data-drop');
        item.classList.remove('reorder-source');
        document.body.classList.remove('reordering');
        if (commit && preview) move(item, target, position);
    }

    list.addEventListener('pointerdown', event => {
        const handle = event.target.closest('.reorder-handle');
        if (!handle || saving || drag || !event.isPrimary || event.button !== 0 || visibleItems().length < 2) return;
        const item = handle.closest('[data-uuid]');
        handle.setPointerCapture(event.pointerId);
        drag = {item, handle, id: event.pointerId, x: event.clientX, y: event.clientY};
    });
    list.addEventListener('pointermove', event => {
        if (event.pointerId !== drag?.id) return;
        if (!drag.preview) {
            if (Math.hypot(event.clientX - drag.x, event.clientY - drag.y) < 5) return;
            drag.preview = document.createElement('div');
            drag.preview.className = 'reorder-preview';
            const label = drag.item.querySelector('[data-reorder-label]');
            drag.preview.textContent = label?.textContent.trim() || drag.handle.getAttribute('aria-label');
            document.body.append(drag.preview);
            document.body.classList.add('reordering');
            drag.item.classList.add('reorder-source');
        }
        drag.x = event.clientX;
        drag.y = event.clientY;
        if (!frame) frame = requestAnimationFrame(draw);
    });
    list.addEventListener('pointerup', event => {
        if (event.pointerId !== drag?.id) return;
        if (drag.preview) {
            drag.x = event.clientX;
            drag.y = event.clientY;
            markTarget();
        }
        finish(true);
    });
    list.addEventListener('lostpointercapture', event => {
        if (event.pointerId === drag?.id) finish(false);
    });
    document.addEventListener('keydown', event => {
        if (event.key === 'Escape') finish(false);
    });
    window.addEventListener('blur', () => finish(false));
}
