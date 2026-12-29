// The browser cannot point to an invalid field that is hidden, and the form would not be sent without any message
document.addEventListener('invalid', event => {
    const form = event.target.form;
    const firstInvalid = form && form.querySelector(':invalid:not(fieldset)');
    const tab = firstInvalid && firstInvalid.closest('.tab-pane');
    if (!tab || event.target !== firstInvalid) {
        return;
    }
    const hiddenFields = firstInvalid.closest('[hidden]');
    if (hiddenFields) {
        hiddenFields.hidden = false;
    }
    bootstrap.Tab.getOrCreateInstance(form.querySelector(`[href="#${tab.id}"]`)).show();
}, true);
