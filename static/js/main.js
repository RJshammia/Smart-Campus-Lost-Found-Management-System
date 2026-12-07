// CampusFind - small helper scripts (plain JavaScript, no frameworks)

document.addEventListener("DOMContentLoaded", function () {

    // 1. Ask for confirmation before dangerous actions (delete, reject, etc.)
    document.querySelectorAll("form[data-confirm]").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            if (!confirm(form.dataset.confirm)) {
                event.preventDefault();
            }
        });
    });

    // 2. Show a preview of the selected image before uploading
    var imageInput = document.getElementById("image");
    var preview = document.getElementById("imagePreview");
    var previewUrl = null;
    if (imageInput && preview) {
        imageInput.addEventListener("change", function () {
            if (previewUrl) {
                URL.revokeObjectURL(previewUrl);
                previewUrl = null;
            }
            var file = imageInput.files[0];
            if (file) {
                if (file.size > 3 * 1024 * 1024) {
                    alert("Image is too large. Maximum size is 3 MB.");
                    imageInput.value = "";
                    preview.style.display = "none";
                    return;
                }
                previewUrl = URL.createObjectURL(file);
                preview.src = previewUrl;
                preview.style.display = "block";
            } else {
                preview.style.display = "none";
            }
        });
    }

    // 3. Character counter for text areas with data-max
    document.querySelectorAll("textarea[data-max]").forEach(function (area) {
        var counter = document.getElementById(area.id + "Count");
        function update() {
            if (counter) counter.textContent = area.value.length + " / " + area.dataset.max;
        }
        area.addEventListener("input", update);
        update();
    });

    // 4. Quick table filter on the admin dashboard
    var tableSearch = document.getElementById("tableSearch");
    var emptyRow = document.getElementById("tableNoMatch");
    if (tableSearch) {
        tableSearch.addEventListener("input", function () {
            var text = tableSearch.value.trim().toLowerCase();
            var visible = 0;
            document.querySelectorAll("#itemsTable tbody tr[data-item-row]").forEach(function (row) {
                var show = row.textContent.toLowerCase().includes(text);
                row.style.display = show ? "" : "none";
                if (show) visible += 1;
            });
            if (emptyRow) {
                emptyRow.style.display = visible === 0 ? "" : "none";
            }
        });
    }

    // 5. Claim status filter buttons on the admin dashboard
    var claimFilterButtons = document.querySelectorAll("[data-claim-filter]");
    if (claimFilterButtons.length) {
        claimFilterButtons.forEach(function (btn) {
            btn.addEventListener("click", function () {
                var filter = btn.dataset.claimFilter;
                claimFilterButtons.forEach(function (b) {
                    b.classList.toggle("active", b === btn);
                });
                var visible = 0;
                document.querySelectorAll("#claimsTable tbody tr[data-claim-status]").forEach(function (row) {
                    var show = filter === "all" || row.dataset.claimStatus === filter;
                    row.style.display = show ? "" : "none";
                    if (show) visible += 1;
                });
                var noClaimsRow = document.getElementById("claimsNoMatch");
                if (noClaimsRow) {
                    noClaimsRow.style.display = visible === 0 ? "" : "none";
                }
            });
        });
    }

    // 6. Client-side check that both passwords match on the registration form
    var registerForm = document.getElementById("registerForm");
    if (registerForm) {
        var passwordInput = document.getElementById("password");
        var confirmInput = document.getElementById("confirm_password");
        function checkMatch() {
            if (confirmInput.value && passwordInput.value !== confirmInput.value) {
                confirmInput.classList.add("is-invalid");
                confirmInput.setCustomValidity("Passwords do not match.");
            } else {
                confirmInput.classList.remove("is-invalid");
                confirmInput.setCustomValidity("");
            }
        }
        passwordInput.addEventListener("input", checkMatch);
        confirmInput.addEventListener("input", checkMatch);
        registerForm.addEventListener("submit", function (event) {
            checkMatch();
            if (passwordInput.value !== confirmInput.value) {
                event.preventDefault();
                confirmInput.focus();
            }
        });
    }

    // 7. Show/hide password toggle buttons
    document.querySelectorAll("[data-toggle-password]").forEach(function (btn) {
        btn.addEventListener("click", function () {
            var input = document.getElementById(btn.dataset.togglePassword);
            var icon = btn.querySelector("i");
            if (!input) return;
            var showing = input.type === "text";
            input.type = showing ? "password" : "text";
            if (icon) {
                icon.className = showing ? "bi bi-eye" : "bi bi-eye-slash";
            }
            btn.setAttribute("aria-label", showing ? "Show password" : "Hide password");
        });
    });

    // 8. Hide success messages automatically after 5 seconds
    setTimeout(function () {
        document.querySelectorAll(".alert-success.alert-dismissible").forEach(function (alertBox) {
            bootstrap.Alert.getOrCreateInstance(alertBox).close();
        });
    }, 5000);
});
