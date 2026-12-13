const healthHistory = Array(30).fill(null);
const observedCounts = { blue: 0, green: 0 };

const setText = (id, value) => {
  const el = document.getElementById(id);
  if (el) el.textContent = value;
};

function renderHistory() {
  const container = document.getElementById('healthHistory');
  container.replaceChildren();

  healthHistory.forEach((status) => {
    const bar = document.createElement('div');
    bar.className = 'health-bar';
    if (status === true) bar.classList.add('success');
    else if (status === false) bar.classList.add('failure');
    container.appendChild(bar);
  });
}

function updateHistory(success) {
  healthHistory.shift();
  healthHistory.push(success);
  renderHistory();
}

function updateStatus(healthy) {
  const badge = document.getElementById('statusBadge');
  badge.textContent = healthy ? 'Operational' : 'Unhealthy';
  badge.className = healthy ? 'badge healthy' : 'badge unhealthy';
  setText('health', healthy ? 'Healthy' : 'Unhealthy');
}

async function refreshDashboard() {
  try {
    const response = await fetch('/api/info', {
      cache: 'no-store',
      signal: AbortSignal.timeout(3000)
    });

    if (!response.ok) throw new Error('API unavailable');

    const data = await response.json();
    const env = String(data.release || 'blue').toLowerCase();

    if (env === 'blue') observedCounts.blue += 1;
    if (env === 'green') observedCounts.green += 1;

    document.body.classList.toggle('green', env === 'green');

    setText('version', `Version ${data.version}`);
    setText('release', `${env.toUpperCase()} ENVIRONMENT`);
    setText('envSlot', env.toUpperCase());
    setText('instance', data.instance);
    setText('region', data.region);
    setText('az', data.availabilityZone);
    setText('uptime', `${data.uptime} seconds`);
    setText('commit', String(data.commit || 'local').slice(0, 8));
    setText(
      'featureStatus',
      data.features && data.features.coupon
        ? `Enabled (${data.features.couponCode || 'SAVE10'})`
        : 'Disabled (v1.0)'
    );
    setText(
      'sampleStats',
      `Browser-observed samples (not ALB configured weights): Blue ${observedCounts.blue} · Green ${observedCounts.green}`
    );
  } catch (error) {
    console.error(error);
  }
}

async function checkHealth() {
  const startMs = performance.now();
  try {
    const response = await fetch('/health', {
      cache: 'no-store',
      signal: AbortSignal.timeout(3000)
    });

    const elapsedMs = Math.round(performance.now() - startMs);
    const healthy = response.ok;

    updateStatus(healthy);
    updateHistory(healthy);

    setText('httpStatus', `HTTP ${response.status}`);
    setText('responseTime', `${elapsedMs} ms`);
  } catch {
    const elapsedMs = Math.round(performance.now() - startMs);
    updateStatus(false);
    updateHistory(false);
    setText('httpStatus', 'Connection failed');
    setText('responseTime', `${elapsedMs} ms (timeout/error)`);
  }

  setText('lastChecked', `Last checked: ${new Date().toLocaleTimeString()}`);
}

async function poll() {
  await Promise.all([refreshDashboard(), checkHealth()]);
  setTimeout(poll, 5000);
}

renderHistory();
poll();
