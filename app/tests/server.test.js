const request = require('supertest');
const app = require('../server');
const release = require('../../release.json');

const originalEnv = { ...process.env };
const originalHealthy = release.healthy;
const originalFeatures = release.features ? { ...release.features } : undefined;
const originalVersion = release.version;

afterEach(() => {
    release.healthy = originalHealthy;
    release.version = originalVersion;
    if (originalFeatures) {
        release.features = { ...originalFeatures };
    } else {
        delete release.features;
    }
    process.env = { ...originalEnv };
});

describe('DeployShield Application Tests', () => {

    test('Home page should return HTTP 200 with ShopShield HTML', async () => {
        const response = await request(app).get('/');
        expect(response.statusCode).toBe(200);
        expect(response.headers['content-type']).toMatch(/text\/html/);
        expect(response.text).toContain('ShopShield');
    });

    test('Monitoring dashboard should return HTTP 200', async () => {
        const response = await request(app).get('/monitor.html');
        expect(response.statusCode).toBe(200);
        expect(response.headers['content-type']).toMatch(/text\/html/);
        expect(response.text).toContain('DeployShield Monitor');
    });

    test('Static CSS and JS assets should return HTTP 200 with valid content types', async () => {
        const assets = [
            { path: '/store.css', type: /text\/css/ },
            { path: '/store.js', type: /javascript/ },
            { path: '/style.css', type: /text\/css/ },
            { path: '/script.js', type: /javascript/ }
        ];

        for (const asset of assets) {
            const response = await request(app).get(asset.path);
            expect(response.statusCode).toBe(200);
            expect(response.headers['content-type']).toMatch(asset.type);
        }
    });

    test('Health endpoint should return HTTP 200 when healthy', async () => {
        release.healthy = true;

        const response = await request(app).get('/health');
        expect(response.statusCode).toBe(200);
        expect(response.body.status).toBe('healthy');
        expect(response.body.version).toBe(release.version);
        expect(response.headers['cache-control']).toBe('no-store');
    });

    test('Unhealthy release should return HTTP 503', async () => {
        release.healthy = false;

        const response = await request(app).get('/health');
        expect(response.statusCode).toBe(503);
        expect(response.body.status).toBe('unhealthy');
    });

    test('FORCE_UNHEALTHY env var should trigger HTTP 503 for fault-injection testing', async () => {
        process.env.FORCE_UNHEALTHY = 'true';

        const response = await request(app).get('/health');
        expect(response.statusCode).toBe(503);
        expect(response.body.status).toBe('unhealthy');
    });

    test('Version endpoint should return release details and DEPLOY_ENV override', async () => {
        process.env.DEPLOY_ENV = 'green';
        process.env.GIT_COMMIT = 'abc1234';

        const response = await request(app).get('/version');
        expect(response.statusCode).toBe(200);
        expect(response.body.version).toBe(release.version);
        expect(response.body.release).toBe('green');
        expect(response.body.commit).toBe('abc1234');
        expect(response.body).toHaveProperty('features');
        expect(response.body.features).toHaveProperty('coupon');
    });

    test('Coupon feature flag should follow release features independently of environment', async () => {
        process.env.DEPLOY_ENV = 'blue';
        release.version = '2.0.0';
        release.features = { coupon: true, couponCode: 'SAVE10', discountPercent: 10 };

        const response = await request(app).get('/version');
        expect(response.statusCode).toBe(200);
        expect(response.body.release).toBe('blue');
        expect(response.body.features.coupon).toBe(true);
        expect(response.body.features.couponCode).toBe('SAVE10');
        expect(response.body.features.discountPercent).toBe(10);
    });

    test('Application info endpoint should return runtime metadata', async () => {
        const response = await request(app).get('/api/info');

        expect(response.statusCode).toBe(200);
        expect(response.body).toHaveProperty('application', 'DeployShield');
        expect(response.body).toHaveProperty('store', 'ShopShield');
        expect(response.body).toHaveProperty('version');
        expect(response.body).toHaveProperty('strategy', 'Blue-Green');
        expect(response.body).toHaveProperty('features');
    });

    test('Invalid route should return HTTP 404', async () => {
        const response = await request(app).get('/invalid-route');

        expect(response.statusCode).toBe(404);
        expect(response.body.error).toBe('Route not found');
    });

    test('Security headers should be enabled without upgrade-insecure-requests', async () => {
        const response = await request(app).get('/');

        expect(response.headers['x-content-type-options']).toBe('nosniff');
        expect(response.headers['x-powered-by']).toBeUndefined();
        expect(response.headers['strict-transport-security']).toBeUndefined();
        expect(response.headers['content-security-policy']).toBeDefined();
        expect(response.headers['content-security-policy']).not.toContain('upgrade-insecure-requests');
    });

});
