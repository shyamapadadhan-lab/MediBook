// Give patients a chance to stop an accidental cancellation.
for (const form of document.querySelectorAll(".cancel-form")) {
    form.addEventListener("submit", function (event) {
        if (!window.confirm("Cancel this appointment?")) {
            event.preventDefault();
        }
    });
}
