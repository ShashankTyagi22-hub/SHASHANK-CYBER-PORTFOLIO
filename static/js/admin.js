document.addEventListener("DOMContentLoaded", () => {

    // =====================================
    // SIDEBAR NAVIGATION
    // =====================================

    const navLinks = document.querySelectorAll(
        ".admin-nav a"
    );

    navLinks.forEach(link => {

        link.addEventListener("click", () => {

            navLinks.forEach(item => {
                item.classList.remove("active");
            });

            link.classList.add("active");

        });

    });


    // =====================================
    // DELETE CONFIRMATION
    // =====================================

    const deleteForms = document.querySelectorAll(
        'form[action$="/delete"]'
    );

    deleteForms.forEach(form => {

        form.addEventListener("submit", (event) => {

            const confirmed = confirm(
                "Are you sure you want to delete this item? This action cannot be undone."
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    });


    // =====================================
    // FILE UPLOAD INFORMATION
    // =====================================

    const fileInputs = document.querySelectorAll(
        'input[type="file"]'
    );

    fileInputs.forEach(input => {

        const info = document.createElement("small");

        info.style.color = "#9baac8";
        info.style.marginTop = "5px";

        input.insertAdjacentElement("afterend", info);

        input.addEventListener("change", () => {

            const files = Array.from(input.files || []);

            if (files.length === 0) {
                info.textContent = "";
                return;
            }

            if (files.length === 1) {
                info.textContent =
                    "Selected: " + files[0].name;
            } else {
                info.textContent =
                    files.length + " files selected";
            }

        });

    });


    // =====================================
    // IMAGE PREVIEW
    // =====================================

    document.querySelectorAll(
        'input[type="file"][accept*="image"]'
    ).forEach(input => {

        const previewContainer = document.createElement("div");

        previewContainer.style.display = "flex";
        previewContainer.style.flexWrap = "wrap";
        previewContainer.style.gap = "10px";
        previewContainer.style.marginTop = "10px";

        input.insertAdjacentElement(
            "afterend",
            previewContainer
        );

        input.addEventListener("change", () => {

            previewContainer.replaceChildren();

            const files = Array.from(input.files || []);

            files.forEach(file => {

                if (!file.type.startsWith("image/")) {
                    return;
                }

                const image = document.createElement("img");

                image.src = URL.createObjectURL(file);

                image.alt = "Upload preview";

                image.style.width = "90px";
                image.style.height = "90px";
                image.style.objectFit = "cover";
                image.style.borderRadius = "10px";
                image.style.border = "1px solid #223050";

                image.addEventListener("load", () => {
                    URL.revokeObjectURL(image.src);
                }, { once: true });

                previewContainer.appendChild(image);

            });

        });

    });


    // =====================================
    // EDIT BUTTONS
    // =====================================

    const editButtons = document.querySelectorAll(
        ".edit-btn"
    );

    editButtons.forEach(button => {

        button.addEventListener("click", () => {

            const type = button.dataset.type;
            const id = button.dataset.id;

            if (!type || !id) {
                alert("Unable to identify this item.");
                return;
            }

            // Backend edit functionality will be added later.
            alert(
                `Edit ${type} #${id}: This feature will be connected to the backend in the next step.`
            );

        });

    });

});
// =====================================
// TOGGLE SKILL EDIT FORM
// =====================================

function toggleSkillEdit(skillId) {

    const form = document.getElementById(
        "edit-skill-" + skillId
    );

    if (!form) return;

    if (form.style.display === "none") {
        form.style.display = "flex";
        form.style.flexWrap = "wrap";
        form.style.gap = "10px";
    } else {
        form.style.display = "none";
    }

}
// =====================================
// TOGGLE PROJECT EDIT FORM
// =====================================

function toggleProjectEdit(projectId) {

    const form = document.getElementById(
        "edit-project-" + projectId
    );

    if (!form) return;

    if (form.style.display === "none") {
        form.style.display = "grid";
    } else {
        form.style.display = "none";
    }

}
// =====================================
// TOGGLE INTERNSHIP EDIT FORM
// =====================================

function toggleInternshipEdit(internshipId) {

    const form = document.getElementById(
        "edit-internship-" + internshipId
    );

    if (!form) return;

    if (form.style.display === "none") {
        form.style.display = "grid";
    } else {
        form.style.display = "none";
    }

}
// =====================================
// TOGGLE EDUCATION EDIT FORM
// =====================================

function toggleEducationEdit(educationId) {

    const form = document.getElementById(
        "edit-education-" + educationId
    );

    if (!form) return;

    if (form.style.display === "none") {
        form.style.display = "grid";
    } else {
        form.style.display = "none";
    }

}
// =====================================
// TOGGLE CERTIFICATE EDIT FORM
// =====================================

function toggleCertificateEdit(certificateId) {

    const form = document.getElementById(
        "edit-certificate-" + certificateId
    );

    if (!form) return;

    if (form.style.display === "none") {
        form.style.display = "grid";
    } else {
        form.style.display = "none";
    }

}
// =====================================
// TOGGLE ACHIEVEMENT EDIT FORM
// =====================================

function toggleAchievementEdit(achievementId) {

    const form = document.getElementById(
        "edit-achievement-" + achievementId
    );

    if (!form) return;

    if (form.style.display === "none") {
        form.style.display = "grid";
    } else {
        form.style.display = "none";
    }

}