document.querySelectorAll(".password-toggle").forEach((button) => {
    const input = document.getElementById(button.getAttribute("aria-controls"));
    if (!input || input.type !== "password") return;

    const icon = button.querySelector("span");
    const showLabel = button.getAttribute("aria-label");

    button.hidden = false;

    button.addEventListener("click", () => {
        const show = input.type === "password";

        input.type = show ? "text" : "password";
        button.setAttribute(
            "aria-label",
            show ? showLabel.replace("Показать", "Скрыть") : showLabel
        );
        icon.textContent = show ? "🙈" : "👁";
    });
});
