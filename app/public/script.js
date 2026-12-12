const history = Array(30).fill(null);

const setText = (id, value) => {
    document.getElementById(id).textContent = value;
};

function renderHistory() {
    const container = document.getElementById(
        "healthHistory"
    );

    container.replaceChildren();

    history.forEach(status => {
        const bar = document.createElement("div");

        bar.className = "health-bar";

        if (status === true) {
            bar.classList.add("success");
        } else if (status === false) {
            bar.classList.add("failure");
        }

        container.appendChild(bar);
    });
}

function updateHistory(success) {
    history.shift();
    history.push(success);
    renderHistory();
}

function updateStatus(healthy) {
    const badge = document.getElementById(
        "statusBadge"
    );

    badge.textContent = healthy
        ? "Operational"
        : "Unhealthy";

    badge.className = healthy
        ? "badge healthy"
        : "badge unhealthy";

    setText(
        "health",
        healthy ? "Healthy" : "Unhealthy"
    );
}

async function refreshDashboard() {
    try {
        const response = await fetch("/api/info", {
            cache: "no-store",
            signal: AbortSignal.timeout(3000)
        });

        if (!response.ok) {
            throw new Error("API unavailable");
        }

        const data = await response.json();

        document.body.classList.toggle(
            "green",
            data.release === "green"
        );

        setText("version", `Version ${data.version}`);

        setText(
            "release",
            `${data.release.toUpperCase()} RELEASE`
        );

        setText("instance", data.instance);
        setText("region", data.region);
        setText("az", data.availabilityZone);
        setText("uptime", `${data.uptime} seconds`);
        setText("commit", data.commit.slice(0, 8));

    } catch (error) {
        console.error(error);
    }
}

async function checkHealth() {
    try {
        const response = await fetch("/health", {
            cache: "no-store",
            signal: AbortSignal.timeout(3000)
        });

        const healthy = response.ok;

        updateStatus(healthy);
        updateHistory(healthy);

        setText(
            "httpStatus",
            `HTTP ${response.status}`
        );

    } catch (error) {
        updateStatus(false);
        updateHistory(false);
        setText("httpStatus", "Connection failed");
    }

    setText(
        "lastChecked",
        `Last checked: ${new Date().toLocaleTimeString()}`
    );
}

async function poll() {
    await Promise.all([
        refreshDashboard(),
        checkHealth()
    ]);

    setTimeout(poll, 5000);
}

renderHistory();
poll();