const request = require('supertest');
const app = require('../server');
const release = require('../../release.json');

afterEach(() => {
    release.healthy = true;
});

describe('DeployShield Application Tests', () => {

    test('Home page should return HTTP 200', async () => {
        const response = await request(app).get('/');
        expect(response.statusCode).toBe(200);
    });

    test('Health endpoint should return HTTP 200', async () => {
        release.healthy = true;

        const response = await request(app).get('/health');
        expect(response.statusCode).toBe(200);
    });

    test('Unhealthy release should return HTTP 503', async () => {
        release.healthy = false;

        const response = await request(app).get('/health');
        expect(response.statusCode).toBe(503);
    });

    test('Version endpoint should return release details', async () => {
        const response = await request(app).get('/version');

        expect(response.statusCode).toBe(200);
        expect(response.body.version).toBe(release.version);
        expect(response.body.release).toBe(release.release);
    });

    test('Application info endpoint should work', async () => {
        const response = await request(app).get('/api/info');

        expect(response.statusCode).toBe(200);
        expect(response.body).toHaveProperty('version');
    });

    test('Invalid route should return HTTP 404', async () => {
        const response = await request(app).get('/invalid-route');

        expect(response.statusCode).toBe(404);
    });

    test('Security headers should be enabled', async () => {
        const response = await request(app).get('/');

        expect(response.headers['x-content-type-options'])
            .toBe('nosniff');
    });

});