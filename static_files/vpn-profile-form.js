document.addEventListener('DOMContentLoaded', () => {
    const groups = document.querySelector('[data-local-password-methods]');
    const localPasswordMethods = groups.dataset.localPasswordMethods.split(' ');
    const methods = document.querySelectorAll('input[name="methods"]');

    // Only Local Password uses the groups. They are disabled when hidden, so the form does not send them.
    function showGroups() {
        groups.hidden = !Array.from(methods).some(method => {
            return method.checked && localPasswordMethods.includes(method.value);
        });
        groups.querySelectorAll('input').forEach(group => {
            group.disabled = groups.hidden;
        });
    }

    methods.forEach(method => method.addEventListener('change', showGroups));
    showGroups();
});
