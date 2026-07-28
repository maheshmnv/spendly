// main.js — students will add JavaScript here as features are built

// How-it-works modal (landing page)
// Replace VIDEO_URL with the real embed URL when ready.
(function () {
    const VIDEO_URL = "https://www.youtube.com/embed/dQw4w9WgXcQ?autoplay=1&rel=0";

    const modal = document.getElementById("how-modal");
    const iframe = document.getElementById("how-modal__iframe");
    const trigger = document.getElementById("how-modal-trigger");

    if (!modal || !iframe || !trigger) return;

    function openModal(event) {
        if (event) event.preventDefault();
        iframe.src = VIDEO_URL;
        modal.hidden = false;
        modal.setAttribute("aria-hidden", "false");
        document.body.style.overflow = "hidden";
    }

    function closeModal() {
        // Clearing src is what stops the YouTube video from playing in the background.
        iframe.src = "";
        modal.hidden = true;
        modal.setAttribute("aria-hidden", "true");
        document.body.style.overflow = "";
    }

    trigger.addEventListener("click", openModal);

    modal.querySelectorAll("[data-how-close]").forEach(function (el) {
        el.addEventListener("click", closeModal);
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && !modal.hidden) closeModal();
    });
})();
