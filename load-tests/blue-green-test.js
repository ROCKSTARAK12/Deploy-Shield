import http from 'k6/http';
import { check, sleep } from 'k6';
import { Counter } from 'k6/metrics';

const BASE_URL = __ENV.BASE_URL || 'http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com';
const VUS = Number(__ENV.VUS || 10);
const DURATION = __ENV.DURATION || '30s';

export const blueResponses = new Counter('blue_responses');
export const greenResponses = new Counter('green_responses');
export const v1Responses = new Counter('v1_responses');
export const v2Responses = new Counter('v2_responses');

export const options = {
  vus: VUS,
  duration: DURATION,
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<1500']
  }
};

export default function () {
  const homeRes = http.get(`${BASE_URL}/`);
  check(homeRes, {
    'home status is 200': (r) => r.status === 200,
    'home contains ShopShield': (r) => r.body && r.body.includes('ShopShield')
  });

  const cssRes = http.get(`${BASE_URL}/store.css`);
  check(cssRes, {
    'store.css status is 200': (r) => r.status === 200
  });

  const jsRes = http.get(`${BASE_URL}/store.js`);
  check(jsRes, {
    'store.js status is 200': (r) => r.status === 200
  });

  const healthRes = http.get(`${BASE_URL}/health`);
  check(healthRes, {
    'health status is 200': (r) => r.status === 200
  });

  const verRes = http.get(`${BASE_URL}/version`);
  const verOk = check(verRes, {
    'version status is 200': (r) => r.status === 200
  });

  if (verOk) {
    try {
      const payload = verRes.json();
      if (payload.release === 'blue') blueResponses.add(1);
      if (payload.release === 'green') greenResponses.add(1);
      if (String(payload.version).startsWith('1.')) v1Responses.add(1);
      if (String(payload.version).startsWith('2.')) v2Responses.add(1);
    } catch {
      // Ignore malformed JSON if any transient error occurs
    }
  }

  sleep(0.5);
}
