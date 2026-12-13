require("dotenv").config();

const express = require("express");
const helmet = require("helmet");
const path = require("path");
const os = require("os");
const release = require("../release.json");

const app = express();
const PORT = process.env.PORT || 3000;

const startedAt = new Date().toISOString();

app.disable("x-powered-by");

// Set PUBLIC_HTTPS=true only after configuring a public HTTPS listener.
// An HTTP-only ALB must not force its CSS/JS/fetch requests onto HTTPS.
const publicHttps = process.env.PUBLIC_HTTPS === "true";
app.use(helmet({
    contentSecurityPolicy: {
        directives: { upgradeInsecureRequests: publicHttps ? [] : null }
    },
    strictTransportSecurity: publicHttps
        ? { maxAge: 31536000, includeSubDomains: true }
        : false
}));
app.use(express.json());

app.use(
    express.static(path.join(__dirname, "public"))
);

// Health check API
app.get("/health", (req, res) => {
    const healthy = release.healthy;

    res.set("Cache-Control", "no-store");

    res.status(healthy ? 200 : 503).json({
        status: healthy ? "healthy" : "unhealthy",
        version: release.version,
        timestamp: new Date().toISOString()
    });
});

// Application version API
app.get("/version", (req, res) => {
    res.set("Cache-Control", "no-store");

    res.json({
        version: release.version,
        release: release.release,
        commit: release.commit || process.env.GIT_COMMIT || "local"
    });
});

// Application information API
app.get("/api/info", (req, res) => {
    res.set("Cache-Control", "no-store");

    res.json({
        application: "DeployShield",
        version: release.version,
        release: release.release,
        status: release.healthy
            ? "healthy"
            : "unhealthy",
        instance: process.env.INSTANCE_ID || os.hostname(),
        region: process.env.AWS_REGION || "Local",
        availabilityZone: process.env.AWS_AZ || "Local",
        commit: release.commit || process.env.GIT_COMMIT || "local",
        startedAt: startedAt,
        uptime: Math.floor(process.uptime()),
        strategy: "Blue-Green"
    });
});

// Unknown API routes
app.use((req, res) => {
    res.status(404).json({
        error: "Route not found"
    });
});

// Start server only when executed directly
if (require.main === module) {
    app.listen(PORT, "0.0.0.0", () => {
        console.log("DeployShield started");
        console.log(`Version: ${release.version}`);
        console.log(`Release: ${release.release}`);
        console.log(`Server: http://localhost:${PORT}`);
    });
}

module.exports = app;