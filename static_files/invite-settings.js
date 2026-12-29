document.addEventListener('DOMContentLoaded', () => {
    const randomPassword = document.getElementById('id_enforce_random_password');
    const form = randomPassword.form;

    function showPasswordFields() {
        form.querySelectorAll('[data-random-password]').forEach(fields => {
            fields.hidden = fields.dataset.randomPassword !== String(randomPassword.checked);
        });
    }

    // The browser cannot point to an invalid field that is hidden, and the form would not be sent without any message
    form.addEventListener('invalid', event => {
        const firstInvalid = form.querySelector(':invalid:not(fieldset)');
        if (event.target !== firstInvalid) {
            return;
        }
        const hiddenFields = firstInvalid.closest('[hidden]');
        if (hiddenFields) {
            hiddenFields.hidden = false;
        }
        const tab = firstInvalid.closest('.tab-pane');
        bootstrap.Tab.getOrCreateInstance(form.querySelector(`[href="#${tab.id}"]`)).show();
    }, true);

    randomPassword.addEventListener('change', showPasswordFields);
    showPasswordFields();
});
