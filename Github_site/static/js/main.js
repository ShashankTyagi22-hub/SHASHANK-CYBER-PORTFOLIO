// SKILLS PROGRESS BARS
document.querySelectorAll(".progress-fill").forEach(bar => {
    const level = Number(bar.dataset.level);

    if (Number.isFinite(level)) {
        bar.style.width = Math.max(0, Math.min(100, level)) + "%";
    }
});
document.addEventListener("DOMContentLoaded", () => {

    // MOBILE NAVIGATION
    const menuToggle = document.getElementById("menuToggle");
    const navLinks = document.getElementById("navLinks");

    if (menuToggle && navLinks) {
        menuToggle.addEventListener("click", () => {
            const open = navLinks.classList.toggle("active");
            menuToggle.setAttribute("aria-expanded", String(open));
        });

        navLinks.querySelectorAll("a").forEach(link => {
            link.addEventListener("click", () => {
                navLinks.classList.remove("active");
                menuToggle.setAttribute("aria-expanded", "false");
            });
        });
    }

    // ANIMATED PARTICLE BACKGROUND
    const canvas = document.getElementById("particlesCanvas");

    if (canvas) {
        const ctx = canvas.getContext("2d");

        if (ctx) {
            let particles = [];
            let width = 0;
            let height = 0;

            function resizeCanvas() {
                width = canvas.clientWidth;
                height = canvas.clientHeight;

                canvas.width = width;
                canvas.height = height;

                particles = Array.from({ length: 45 }, () => ({
                    x: Math.random() * width,
                    y: Math.random() * height,
                    vx: (Math.random() - 0.5) * 0.6,
                    vy: (Math.random() - 0.5) * 0.6,
                    radius: Math.random() * 2 + 1
                }));
            }

            function animate() {
                ctx.clearRect(0, 0, width, height);

                particles.forEach((p, i) => {
                    p.x += p.vx;
                    p.y += p.vy;

                    if (p.x < 0 || p.x > width) p.vx *= -1;
                    if (p.y < 0 || p.y > height) p.vy *= -1;

                    ctx.beginPath();
                    ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
                    ctx.fillStyle = "#4da3ff";
                    ctx.fill();

                    for (let j = i + 1; j < particles.length; j++) {
                        const q = particles[j];
                        const distance = Math.hypot(p.x - q.x, p.y - q.y);

                        if (distance < 130) {
                            ctx.beginPath();
                            ctx.moveTo(p.x, p.y);
                            ctx.lineTo(q.x, q.y);
                            ctx.strokeStyle =
                                `rgba(77, 163, 255, ${0.15 * (1 - distance / 130)})`;
                            ctx.stroke();
                        }
                    }
                });

                requestAnimationFrame(animate);
            }

            resizeCanvas();
            window.addEventListener("resize", resizeCanvas);
            animate();
        }
    }

    // CONTACT FORM
    const contactForm = document.getElementById("contactForm");
    const contactStatus = document.getElementById("contactStatus");

    if (contactForm && contactStatus) {
        contactForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const formData = new FormData(contactForm);

            const payload = {
                name: String(formData.get("name") || "").trim(),
                email: String(formData.get("email") || "").trim(),
                message: String(formData.get("message") || "").trim()
            };

            if (!payload.name || !payload.email || !payload.message) {
                contactStatus.textContent = "Please fill in all fields.";
                return;
            }

            const submitButton = contactForm.querySelector(
                'button[type="submit"]'
            );

            submitButton.disabled = true;
            contactStatus.textContent = "Sending message...";

            try {
                const response = await fetch("/api/contact", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(payload)
                });

                const result = await response.json();

                if (!response.ok) {
                    throw new Error(result.error || "Unable to send message.");
                }

                contactStatus.textContent =
                    result.message || "Message sent successfully!";

                contactForm.reset();

            } catch (error) {
                contactStatus.textContent =
                    error.message || "Something went wrong.";
            } finally {
                submitButton.disabled = false;
            }
        });
    }

});