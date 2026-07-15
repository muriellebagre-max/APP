function showToast(message, duration = 2200) {
  const toast = document.getElementById('toast');
  if (!toast) return;
  toast.textContent = message;
  toast.classList.add('show');
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => toast.classList.remove('show'), duration);
}

function getCsrfToken() {
  const named = document.querySelector('input[name="csrf_token"]');
  if (named) return named.value;
  const global = document.getElementById('global-csrf');
  return global ? global.value : '';
}

function initCartButtons() {
  const buttons = document.querySelectorAll('.add-btn');
  const cartBar = document.getElementById('cart-bar');
  const cartCount = document.getElementById('cart-count');
  const cartTotal = document.getElementById('cart-total');

  buttons.forEach(btn => {
    btn.addEventListener('click', async () => {
      const produitId = btn.dataset.id;
      const form = new FormData();
      form.append('produit_id', produitId);
      form.append('csrf_token', getCsrfToken());

      try {
        const res = await fetch('/api/panier/ajouter', { method: 'POST', body: form });
        if (!res.ok) throw new Error('refuse');
        const data = await res.json();
        btn.classList.add('added');
        btn.textContent = '✓';
        setTimeout(() => { btn.textContent = '+'; btn.classList.remove('added'); }, 700);

        if (cartBar) {
          cartBar.style.display = 'flex';
          cartCount.textContent = data.articles + (data.articles > 1 ? ' articles' : ' article');
          cartTotal.textContent = data.total.toLocaleString('fr-FR').replace(/\u202f|,/g, ' ') + ' FCFA →';
        }
        showToast('Ajouté au panier');
      } catch (err) {
        showToast("Impossible d'ajouter cet article");
      }
    });
  });
}

function initTabFilter(rowId, cardSelector, allLabel) {
  const row = document.getElementById(rowId);
  if (!row) return;
  const cards = document.querySelectorAll(cardSelector);
  row.addEventListener('click', (e) => {
    const chip = e.target.closest('.chip');
    if (!chip) return;
    row.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
    chip.classList.add('active');
    const tab = chip.dataset.tab;
    cards.forEach(card => {
      const show = (allLabel && tab === allLabel) || card.dataset.tab === tab;
      card.style.display = show ? '' : 'none';
    });
  });
}

function initPayMethods() {
  const methods = document.querySelectorAll('.pay-method');
  const input = document.getElementById('moyen-input');
  if (!methods.length || !input) return;
  methods.forEach(m => {
    m.addEventListener('click', () => {
      methods.forEach(x => x.classList.remove('selected'));
      m.classList.add('selected');
      input.value = m.dataset.id;
    });
  });
}

function initPayForm() {
  const form = document.getElementById('pay-form');
  if (!form) return;
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = new FormData(form);
    try {
      const res = await fetch(form.action, { method: 'POST', body: data });
      const json = await res.json();
      if (json.ok) {
        showToast('Paiement confirmé — référence ' + json.reference);
        setTimeout(() => { window.location.href = form.dataset.redirect; }, 1200);
      } else {
        showToast('Le paiement a échoué, réessayez.');
      }
    } catch (err) {
      showToast('Erreur réseau, réessayez.');
    }
  });
}

document.addEventListener('DOMContentLoaded', () => {
  initCartButtons();
  initTabFilter('tab-row-produits', '.product-card');
  initTabFilter('tab-row-artisans', '.artisan-card', 'Tous');
  initPayMethods();
  initPayForm();
});
