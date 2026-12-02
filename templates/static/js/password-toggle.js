// Show or hide a typed password (eye button next to a password field).
document.querySelectorAll(".pw-toggle").forEach(function (btn) {
    var input = document.getElementById(btn.getAttribute("aria-controls"));
    if (!input) { return; }
    btn.addEventListener("click", function () {
        var show = input.type === "password";
        input.type = show ? "text" : "password";
        btn.setAttribute("aria-pressed", show ? "true" : "false");
        btn.setAttribute("aria-label", show ? "Hide password" : "Show password");
        btn.title = show ? "Hide password" : "Show password";
        input.focus();
    });
});
