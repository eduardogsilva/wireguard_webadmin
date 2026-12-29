document.addEventListener('DOMContentLoaded', () => {
    const randomPassword = document.getElementById('id_enforce_random_password');
    const form = randomPassword.form;

    function showPasswordFields() {
        form.querySelectorAll('[data-random-password]').forEach(fields => {
            fields.hidden = fields.dataset.randomPassword !== String(randomPassword.checked);
        });
    }

    randomPassword.addEventListener('change', showPasswordFields);
    showPasswordFields();
});
