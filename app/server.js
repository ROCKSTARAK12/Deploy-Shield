require("dotenv").config({ quiet: true });

const express = require("express");
const helmet = require("helmet");
const path = require("path");
const os = require("os");
const release = require("../release.json");

const app = express();
const PORT = process.env.PORT || 3000;

const startedAt = new Date().toISOString();

function getDeploymentEnv() {
    return process.env.DEPLOY_ENV || release.release || "blue";
}

function getFeatures() {
    if (release.features && typeof release.features === "object") {
        return {
            coupon: Boolean(release.features.coupon),
            couponCode: release.features.couponCode || "SAVE10",
            discountPercent: Number(release.features.discountPercent) || 10
        };
    }

    const major = Number(String(release.version || "1").split(".")[0]) || 1;
    return {
        coupon: major >= 2,
        couponCode: "SAVE10",
        discountPercent: 10
    };
}

function isHealthy() {
    if (process.env.FORCE_UNHEALTHY === "true") {
        return false;
    }
    return Boolean(release.healthy);
}

app.disable("x-powered-by");

// Note: HTTPS is required for real production deployments.
// upgradeInsecureRequests is disabled here because the demo ALB serves HTTP on port 80.
app.use(
    helmet({
        contentSecurityPolicy: {
            directives: {
                upgradeInsecureRequests: null
            }
        },
        strictTransportSecurity: false
    })
);
app.use(express.json());

app.use(express.static(path.join(__dirname, "public")));

// Health check API
app.get("/health", (req, res) => {
    const healthy = isHealthy();

    res.set("Cache-Control", "no-store");

    res.status(healthy ? 200 : 503).json({
        status: healthy ? "healthy" : "unhealthy",
        version: release.version,
        release: getDeploymentEnv(),
        timestamp: new Date().toISOString()
    });
});

// Application version API
app.get("/version", (req, res) => {
    res.set("Cache-Control", "no-store");

    res.json({
        version: release.version,
        release: getDeploymentEnv(),
        commit: process.env.GIT_COMMIT || "local",
        features: getFeatures()
    });
});

// Application information API
app.get("/api/info", (req, res) => {
    const healthy = isHealthy();

    res.set("Cache-Control", "no-store");

    res.json({
        application: "DeployShield",
        store: "ShopShield",
        version: release.version,
        release: getDeploymentEnv(),
        status: healthy ? "healthy" : "unhealthy",
        instance: process.env.INSTANCE_ID || os.hostname(),
        region: process.env.AWS_REGION || "Local",
        availabilityZone: process.env.AWS_AZ || "Local",
        commit: process.env.GIT_COMMIT || "local",
        startedAt: startedAt,
        uptime: Math.floor(process.uptime()),
        strategy: "Blue-Green",
        features: getFeatures()
    });
});

// Unknown routes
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
        console.log(`Environment: ${getDeploymentEnv()}`);
        console.log(`Server: http://localhost:${PORT}`);
    });
}

module.exports = app;
