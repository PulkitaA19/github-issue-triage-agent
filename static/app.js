const SAMPLES = {
    security: {
        title: "SQL Injection in /api/v1/auth/reset-password",
        author: "security-auditor",
        repository: "acme-corp/api-gateway",
        body: "Passing \"' OR 1=1; --\" as token bypasses validation and resets the root administrator password directly in production."
    },
    api_bug: {
        title: "500 Internal Server Error when fetching user profile without avatar",
        author: "frontend-team",
        repository: "acme-corp/api-gateway",
        body: "GET /api/v1/users/me returns a 500 status code if user has not uploaded an avatar. Expected 200 with default null avatar."
    },
    vague: {
        title: "The app crashed",
        author: "guest-user",
        repository: "acme-corp/api-gateway",
        body: "I clicked a button and the screen went blank. Please fix it soon."
    }
};

document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("triage-form");
    const submitBtn = document.getElementById("submit-btn");
    const modelIndicator = document.getElementById("model-indicator");
    const latencyText = document.getElementById("latency-text");
    const emptyState = document.getElementById("empty-state");
    const resultView = document.getElementById("result-view");

    // Fetch health check for model metadata
    fetch("/health")
        .then((res) => res.json())
        .then((data) => {
            modelIndicator.textContent = `Model: ${data.model || "active"}`;
        })
        .catch(() => {
            modelIndicator.textContent = "API offline";
        });

    // Preset Scenario Buttons
    document.querySelectorAll(".btn-chip").forEach((btn) => {
        btn.addEventListener("click", () => {
            const scenario = SAMPLES[btn.dataset.sample];
            if (!scenario) return;

            document.getElementById("title").value = scenario.title;
            document.getElementById("author").value = scenario.author;
            document.getElementById("repository").value = scenario.repository;
            document.getElementById("body").value = scenario.body;
        });
    });

    // Form Submission
    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        const payload = {
            title: document.getElementById("title").value.trim(),
            author: document.getElementById("author").value.trim(),
            repository: document.getElementById("repository").value.trim(),
            body: document.getElementById("body").value.trim()
        };

        submitBtn.disabled = true;
        submitBtn.textContent = "Analyzing issue...";
        latencyText.textContent = "Sending to Groq...";

        const startTime = performance.now();

        try {
            const response = await fetch("/api/v1/triage", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            const elapsed = ((performance.now() - startTime) / 1000).toFixed(2);

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || "Triage processing failed");
            }

            const result = await response.json();
            latencyText.textContent = `Completed in ${elapsed}s`;
            renderResult(result);
        } catch (err) {
            latencyText.textContent = "Error";
            alert(`Request failed: ${err.message}`);
        } finally {
            submitBtn.disabled = false;
            submitBtn.textContent = "Run Triage";
        }
    });

    function renderResult(data) {
        emptyState.classList.add("hidden");
        resultView.classList.remove("hidden");

        // Badges
        const badgeType = document.getElementById("badge-type");
        const badgeSeverity = document.getElementById("badge-severity");
        const badgeComponent = document.getElementById("badge-component");

        badgeType.textContent = data.issue_type;
        badgeSeverity.textContent = data.severity;
        badgeComponent.textContent = data.component;

        badgeSeverity.className = `badge ${data.severity}`;

        // GitHub Labels
        const labelsContainer = document.getElementById("labels-container");
        labelsContainer.innerHTML = "";
        (data.labels || []).forEach((label) => {
            const span = document.createElement("span");
            span.className = "tag-pill";
            span.textContent = label;
            labelsContainer.appendChild(span);
        });

        // Content fields
        document.getElementById("reasoning-text").textContent = data.reasoning;
        document.getElementById("reply-text").textContent = data.preliminary_response;
    }
});