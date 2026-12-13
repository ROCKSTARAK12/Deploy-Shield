const request = require("supertest");
const app = require("../server");
const release = require("../../release.json");

describe("DeployShield HTTP contract", () => {
    test("serves the dashboard and security headers", async () => {
        const response = await request(app).get("/").expect(200);
        expect(response.headers["content-type"]).toMatch(/html/);
        expect(response.text).toContain("DeployShield");
        expect(response.headers["x-powered-by"]).toBeUndefined();
        expect(response.headers["content-security-policy"]).toBeDefined();
    });

    test.each(["/style.css", "/script.js"])("serves dashboard asset %s", async (asset) => {
        await request(app).get(asset).expect(200);
    });

    test("reports healthy release with non-cacheable health response", async () => {
        const response = await request(app).get("/health").expect(200);
        expect(response.body).toMatchObject({ status: "healthy", version: release.version });
        expect(Number.isNaN(Date.parse(response.body.timestamp))).toBe(false);
        expect(response.headers["cache-control"]).toBe("no-store");
    });

    test("returns 503 for an unhealthy release", async () => {
        const originalHealthy = release.healthy;
        try {
            release.healthy = false;
            const response = await request(app).get("/health").expect(503);
            expect(response.body.status).toBe("unhealthy");
            const info = await request(app).get("/api/info").expect(200);
            expect(info.body.status).toBe("unhealthy");
        } finally {
            release.healthy = originalHealthy;
        }
    });

    test("exposes the deployed version and release", async () => {
        const response = await request(app).get("/version").expect(200);
        expect(response.body).toMatchObject({ version: release.version, release: release.release });
        expect(typeof response.body.commit).toBe("string");
        expect(response.headers["cache-control"]).toBe("no-store");
    });

    test("exposes dashboard runtime information", async () => {
        const response = await request(app).get("/api/info").expect(200);
        expect(response.body).toMatchObject({ application: "DeployShield", version: release.version, release: release.release, strategy: "Blue-Green", status: "healthy" });
        expect(response.body.uptime).toBeGreaterThanOrEqual(0);
        expect(Number.isNaN(Date.parse(response.body.startedAt))).toBe(false);
        expect(response.headers["cache-control"]).toBe("no-store");
    });

    test("returns a JSON 404 for an unknown endpoint", async () => {
        const response = await request(app).get("/api/not-found").expect(404);
        expect(response.body).toEqual({ error: "Route not found" });
    });
});


describe("Public transport security headers", () => {
    const original = process.env.PUBLIC_HTTPS;
    afterEach(() => {
        if (original === undefined) delete process.env.PUBLIC_HTTPS;
        else process.env.PUBLIC_HTTPS = original;
    });
    test("HTTP demo keeps CSP without upgrading assets to unavailable HTTPS", async () => {
        process.env.PUBLIC_HTTPS = "false";
        let httpApp;
        jest.isolateModules(() => { httpApp = require("../server"); });
        const response = await request(httpApp).get("/").expect(200);
        expect(response.headers["content-security-policy"]).toContain("script-src 'self'");
        expect(response.headers["content-security-policy"]).not.toContain("upgrade-insecure-requests");
        expect(response.headers["strict-transport-security"]).toBeUndefined();
    });
    test("HTTPS deployments retain request upgrades and HSTS", async () => {
        process.env.PUBLIC_HTTPS = "true";
        let httpsApp;
        jest.isolateModules(() => { httpsApp = require("../server"); });
        const response = await request(httpsApp).get("/").expect(200);
        expect(response.headers["content-security-policy"]).toContain("upgrade-insecure-requests");
        expect(response.headers["strict-transport-security"]).toContain("max-age=31536000");
    });
});
