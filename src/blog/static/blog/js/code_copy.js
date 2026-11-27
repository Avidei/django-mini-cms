document.addEventListener("DOMContentLoaded", function () {

    document.querySelectorAll("pre").forEach((codeBlock) => {

        const codeElement = codeBlock.querySelector("code");
        if (!codeElement) return;

        const button = document.createElement("button");
        button.textContent = "Copy";
        button.classList.add("copy-btn");

        button.addEventListener("click", async () => {
            try {
                await navigator.clipboard.writeText(codeElement.innerText);
                button.textContent = "Copied!";
                setTimeout(() => {
                    button.textContent = "Copy";
                }, 2000);
            } catch (err) {
                console.error("Copy failed", err);
            }
        });

        codeBlock.style.position = "relative";
        button.style.position = "absolute";
        button.style.top = "5px";
        button.style.right = "5px";

        codeBlock.appendChild(button);
    });

});