'use strict';

const $ = (id) => document.getElementById(id);

const formatINR = (amount) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0
  }).format(amount);

const CATALOGUE = [
  {
    id: 'h1',
    name: 'Studio Wireless Headphones',
    category: 'Audio',
    price: 4499,
    shape: 'headphones',
    desc: 'Active noise isolation, 40-hour battery, USB-C fast charge.'
  },
  {
    id: 'm1',
    name: 'Arc Wireless Mouse',
    category: 'Accessories',
    price: 1499,
    shape: 'mouse',
    desc: 'Silent tactile switches, dual Bluetooth & 2.4 GHz receiver.'
  },
  {
    id: 'k1',
    name: 'Type 75 Mechanical Keyboard',
    category: 'Accessories',
    price: 3299,
    shape: 'keyboard',
    desc: 'Compact 75% layout with PBT keycaps and aluminium frame.'
  },
  {
    id: 's1',
    name: 'Pocket Portable Speaker',
    category: 'Audio',
    price: 2499,
    shape: 'speaker',
    desc: 'IPX5 splash-resistant body with balanced 12W acoustic driver.'
  },
  {
    id: 'c1',
    name: 'Everyday 6-in-1 USB-C Hub',
    category: 'Accessories',
    price: 1999,
    shape: 'hub',
    desc: '4K HDMI output, 100W power delivery, SD & USB 3.0 ports.'
  },
  {
    id: 'e1',
    name: 'Air Mini True Wireless Earbuds',
    category: 'Audio',
    price: 2999,
    shape: 'earbuds',
    desc: 'Dual-mic call clarity with pocket-sized charging case.'
  }
];

const SHAPES = {
  headphones:
    '<path d="M55 105V83a65 65 0 0 1 130 0v22" fill="none" stroke="#283640" stroke-width="16"/><rect x="43" y="95" width="40" height="69" rx="18" fill="#344956"/><rect x="157" y="95" width="40" height="69" rx="18" fill="#344956"/>',
  mouse:
    '<rect x="78" y="23" width="84" height="150" rx="42" fill="#344956"/><path d="M120 24v59M79 83h82" stroke="#91a3ad" stroke-width="2"/><rect x="115" y="39" width="10" height="24" rx="5" fill="#b5c3ca"/>',
  keyboard:
    '<rect x="16" y="49" width="208" height="102" rx="9" fill="#344956"/>' +
    Array.from(
      { length: 48 },
      (_, i) =>
        `<rect x="${25 + (i % 12) * 16}" y="${59 + Math.floor(i / 12) * 19}" width="12" height="14" rx="2" fill="#c6d0d5"/>`
    ).join(''),
  speaker:
    '<rect x="49" y="44" width="142" height="116" rx="28" fill="#344956"/>' +
    Array.from(
      { length: 54 },
      (_, i) =>
        `<circle cx="${65 + (i % 9) * 14}" cy="${63 + Math.floor(i / 9) * 15}" r="2" fill="#a2b0b8"/>`
    ).join(''),
  hub:
    '<rect x="32" y="73" width="154" height="57" rx="10" fill="#8799a5"/><path d="M186 101h24q15 0 15-18V56" fill="none" stroke="#344956" stroke-width="6"/><rect x="215" y="42" width="20" height="17" rx="3" fill="#344956"/><path d="M50 112h25m12 0h25m12 0h25" stroke="#25343e" stroke-width="8"/>',
  earbuds:
    '<rect x="58" y="88" width="124" height="80" rx="28" fill="#aebdc6"/><path d="M59 116h122" stroke="#6d828e" stroke-width="2"/><g fill="#344956"><rect x="77" y="26" width="28" height="65" rx="14"/><rect x="135" y="26" width="28" height="65" rx="14"/></g>'
};

function renderArt(shape, label) {
  return `<svg viewBox="0 0 240 200" role="img" aria-label="${label} illustration"><ellipse cx="120" cy="179" rx="76" ry="8" fill="#17232d" opacity=".09"/>${SHAPES[shape]}</svg>`;
}

let cart = {};
let savedCoupon = '';
try {
  cart = JSON.parse(localStorage.getItem('shopshield-cart') || '{}') || {};
  savedCoupon = localStorage.getItem('shopshield-coupon') || '';
} catch {
  cart = {};
  savedCoupon = '';
}

let activeCategory = 'All';
let couponEnabled = false;
let couponApplied = false;
let expectedCouponCode = 'SAVE10';
let discountPercent = 10;

const bagDialog = $('bag');
$('heroart').innerHTML = renderArt('headphones', 'Studio Wireless Headphones');

function renderCatalogue() {
  const query = $('search').value.trim().toLowerCase();
  const sortBy = $('sort').value;

  const filtered = CATALOGUE.filter(
    (item) =>
      (activeCategory === 'All' || item.category === activeCategory) &&
      (item.name.toLowerCase().includes(query) ||
        item.desc.toLowerCase().includes(query) ||
        item.category.toLowerCase().includes(query))
  );

  if (sortBy === 'low') filtered.sort((a, b) => a.price - b.price);
  if (sortBy === 'high') filtered.sort((a, b) => b.price - a.price);

  $('categories').innerHTML = ['All', 'Audio', 'Accessories']
    .map(
      (cat) =>
        `<button type="button" class="filter ${cat === activeCategory ? 'active' : ''}" data-filter="${cat}">${cat}</button>`
    )
    .join('');

  if (!filtered.length) {
    $('products').innerHTML =
      '<div class="empty-results">No products matched your search. Clear filters to view all items.</div>';
    return;
  }

  $('products').innerHTML = filtered
    .map(
      (item) => `
      <article class="product">
        <div class="product-art">${renderArt(item.shape, item.name)}</div>
        <div class="product-body">
          <div class="product-meta">
            <span>${item.category}</span>
            <span>In stock</span>
          </div>
          <h3>${item.name}</h3>
          <p class="product-desc">${item.desc}</p>
          <div class="price-row">
            <strong>${formatINR(item.price)}</strong>
            <button type="button" class="btn-outline" data-add="${item.id}">Add to bag</button>
          </div>
        </div>
      </article>`
    )
    .join('');
}

function updateCart() {
  let subtotal = 0;
  let totalItems = 0;

  const rows = CATALOGUE.filter((item) => Number.isInteger(cart[item.id]) && cart[item.id] > 0);

  if (!rows.length) {
    $('items').innerHTML =
      '<p class="bag-empty">Your bag is empty. Add products from the catalogue to place a demo order.</p>';
  } else {
    $('items').innerHTML = rows
      .map((item) => {
        const qty = cart[item.id];
        const lineTotal = qty * item.price;
        subtotal += lineTotal;
        totalItems += qty;
        return `
          <div class="item">
            <div class="item-info">
              <strong>${item.name}</strong><br>
              <span>${formatINR(item.price)} &times; ${qty} = ${formatINR(lineTotal)}</span>
            </div>
            <div class="item-controls">
              <button type="button" class="qty-btn" data-minus="${item.id}" aria-label="Decrease quantity of ${item.name}">-</button>
              <span>${qty}</span>
              <button type="button" class="qty-btn" data-add="${item.id}" aria-label="Increase quantity of ${item.name}">+</button>
              <button type="button" class="remove-btn" data-remove="${item.id}" aria-label="Remove ${item.name} from bag">Remove</button>
            </div>
          </div>`;
      })
      .join('');
  }

  const discount =
    couponEnabled && couponApplied && subtotal > 0
      ? Math.round((subtotal * discountPercent) / 100)
      : 0;
  const discountedSubtotal = subtotal - discount;
  const shipping = subtotal === 0 || discountedSubtotal >= 2999 ? 0 : 99;
  const finalTotal = discountedSubtotal + shipping;

  $('count').textContent = String(totalItems);
  $('subtotal').textContent = formatINR(subtotal);
  $('discountRow').hidden = discount === 0;
  $('discountCodeLabel').textContent = expectedCouponCode;
  $('discountAmount').textContent = `-${formatINR(discount)}`;
  $('shipping').textContent = subtotal === 0 ? formatINR(0) : shipping === 0 ? 'Free' : formatINR(shipping);
  $('total').textContent = formatINR(finalTotal);
  $('order').disabled = totalItems === 0;

  try {
    localStorage.setItem('shopshield-cart', JSON.stringify(cart));
    localStorage.setItem('shopshield-coupon', couponApplied ? expectedCouponCode : '');
  } catch {
    // Ignore storage quota errors in restricted browsing modes
  }
}

let toastTimer;
function showToast(message) {
  const toast = $('toast');
  toast.textContent = message;
  toast.style.display = 'block';
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toast.style.display = 'none';
  }, 2000);
}

document.addEventListener('click', (event) => {
  const trigger = event.target.closest('[data-add],[data-minus],[data-remove],[data-filter],[data-category]');
  if (!trigger) return;

  const data = trigger.dataset;
  if (data.filter || data.category) {
    activeCategory = data.filter || data.category;
    renderCatalogue();
    return;
  }

  if (data.add) {
    cart[data.add] = (cart[data.add] || 0) + 1;
    updateCart();
    showToast('Added to bag');
    return;
  }

  if (data.minus) {
    const nextQty = Math.max(0, (cart[data.minus] || 0) - 1);
    if (nextQty === 0) {
      delete cart[data.minus];
    } else {
      cart[data.minus] = nextQty;
    }
    updateCart();
    return;
  }

  if (data.remove) {
    delete cart[data.remove];
    updateCart();
  }
});

$('search').addEventListener('input', renderCatalogue);
$('sort').addEventListener('change', renderCatalogue);

$('cartOpen').addEventListener('click', () => {
  $('confirmation').hidden = true;
  $('confirmation').textContent = '';
  bagDialog.showModal();
});

$('close').addEventListener('click', () => bagDialog.close());

bagDialog.addEventListener('click', (event) => {
  if (event.target === bagDialog) {
    bagDialog.close();
  }
});

function applyCouponCode(rawCode) {
  const code = rawCode.trim().toUpperCase();
  const msg = $('couponMessage');

  if (!couponEnabled) {
    couponApplied = false;
    msg.textContent = '';
    msg.className = 'coupon-msg';
    return;
  }

  if (code === expectedCouponCode) {
    couponApplied = true;
    msg.textContent = `${discountPercent}% discount (${expectedCouponCode}) applied.`;
    msg.className = 'coupon-msg valid';
  } else {
    couponApplied = false;
    msg.textContent = `Invalid code. Try ${expectedCouponCode} for ${discountPercent}% off.`;
    msg.className = 'coupon-msg';
  }
  updateCart();
}

$('apply').addEventListener('click', () => {
  applyCouponCode($('coupon').value);
});

$('checkout').addEventListener('submit', (event) => {
  event.preventDefault();
  const hasItems = CATALOGUE.some((item) => cart[item.id] > 0);
  if (!hasItems) return;

  const customerName = $('customer').value.trim() || 'Customer';
  const city = $('city').value.trim() || 'India';
  const finalAmount = $('total').textContent;
  const orderId = 'SS-' + Date.now().toString(36).toUpperCase();

  cart = {};
  couponApplied = false;
  savedCoupon = '';
  updateCart();

  $('checkout').reset();
  $('couponMessage').textContent = '';
  $('couponMessage').className = 'coupon-msg';

  const conf = $('confirmation');
  conf.hidden = false;
  conf.textContent = `Demo order ${orderId} confirmed for ${customerName} (${city}) — Total ${finalAmount}. No payment was collected.`;
});

async function refreshReleaseInfo() {
  try {
    const res = await fetch('/version', { cache: 'no-store' });
    if (!res.ok) throw new Error('Version fetch failed');
    const info = await res.json();
    if (!info.version) throw new Error('Invalid version payload');

    const majorVersion = Number(String(info.version).split('.')[0]) || 1;
    couponEnabled = Boolean(info.features && info.features.coupon) || majorVersion >= 2;
    expectedCouponCode = (info.features && info.features.couponCode) || 'SAVE10';
    discountPercent = (info.features && Number(info.features.discountPercent)) || 10;

    // Theme reflects active deployment slot (blue vs green); feature availability follows application version/flags.
    document.body.classList.toggle('green', info.release === 'green');
    $('sale').hidden = !couponEnabled;
    $('releaseBanner').hidden = !couponEnabled;
    $('couponArea').hidden = !couponEnabled;

    $('topVersion').textContent = `· v${info.version} (${info.release})`;
    $('release').textContent = `Release v${info.version} · ${info.release} · ${String(info.commit || 'local').slice(0, 7)}`;

    if (couponEnabled && savedCoupon && savedCoupon.toUpperCase() === expectedCouponCode && !couponApplied) {
      $('coupon').value = expectedCouponCode;
      applyCouponCode(expectedCouponCode);
    } else if (!couponEnabled) {
      couponApplied = false;
    }

    updateCart();
  } catch {
    $('release').textContent = 'Release status unavailable';
  }
}

renderCatalogue();
updateCart();
refreshReleaseInfo();
setInterval(refreshReleaseInfo, 5000);
