// Happy Hippie Deliveries — v5.3 (images inserted, null-safe, Cash App QR)
document.addEventListener("DOMContentLoaded", () => {
  /*******************
   * 1) BRAND ASSETS (wired with working links)
   *******************/
  const BRAND_ASSETS = {
    mascotUrl:
      "https://images.unsplash.com/photo-1592861956120-e524fc739696?q=80&w=1200&auto=format&fit=crop",
    logoUrl:
      "https://images.unsplash.com/photo-1603354350317-6f7aaa5911c5?q=80&w=1200&auto=format&fit=crop",
    tieDyeBgUrl:
      "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?q=80&w=1600&auto=format&fit=crop",
    tankBearUrl:
      "https://images.unsplash.com/photo-1603349206294-3a0a2c6fa4ff?q=80&w=1200&auto=format&fit=crop",
    stickerTrioUrl:
      "https://images.unsplash.com/photo-1543852786-1cf6624b9987?q=80&w=1200&auto=format&fit=crop",
    squarePromoUrl:
      "https://images.unsplash.com/photo-1545239351-1141bd82e8a6?q=80&w=800&auto=format&fit=crop",
    cashAppQrUrl: "" // optional: paste your actual QR image URL here (will override generated one)
  };

  /*******************
   * 2) CONFIG
   *******************/
  const CONFIG = {
    businessName: "Happy Hippie Deliveries",
    tagline: "What you want, when you want it!",
    adminPin: "HHD-ADMIN-420", // change if you want
    currency: "USD",
    promoText: "FREE GRAM on first order! Use code HIPPY10.",
    cashTag: "dennisc23707", // your Cash App cashtag (no $)
    cardLink: "" // add Stripe/Square checkout link if you have one
  };

  /*******************
   * 3) IMAGE HELPERS
   *******************/
  const FALLBACKS = {
    product:
      "https://images.unsplash.com/photo-1556227701-61de8c8aa8df?q=80&w=1200&auto=format&fit=crop"
  };
  const resolveImg = (url, fallback = FALLBACKS.product) => url || fallback;

  /*******************
   * 4) SEED PRODUCTS — photos wired
   *******************/
  const seedProducts = [
    // Pre-rolls
    {
      name: "House Pre-Roll 1g",
      price: 9.0,
      category: "Pre-Rolls",
      stock: 60,
      image:
        "https://images.unsplash.com/photo-1563201515-adbe35c669c5?q=80&w=1200&auto=format&fit=crop"
    },
    {
      name: "Pre-Roll 3-Pack",
      price: 24.0,
      category: "Pre-Rolls",
      stock: 40,
      image:
        "https://images.unsplash.com/photo-1620219400975-84f43191d459?q=80&w=1200&auto=format&fit=crop"
    },
    {
      name: "Cones 109mm (bulk)",
      price: 12.0,
      category: "Pre-Rolls",
      stock: 25,
      image:
        "https://images.unsplash.com/photo-1519414442781-fbd745c5b497?q=80&w=1200&auto=format&fit=crop"
    },

    // Flower
    {
      name: "Top-Shelf Flower (⅛oz)",
      price: 35.0,
      category: "Flower",
      stock: 30,
      image:
        "https://images.unsplash.com/photo-1547496502-affa22d38842?q=80&w=1200&auto=format&fit=crop"
    },
    {
      name: "Exotic Flower (⅛oz)",
      price: 45.0,
      category: "Flower",
      stock: 20,
      image:
        "https://images.unsplash.com/photo-1511664013-df7f8cfb6062?q=80&w=1200&auto=format&fit=crop"
    },

    // Concentrates / Wax
    {
      name: "Shatter 1g",
      price: 25.0,
      category: "Concentrates",
      stock: 22,
      image:
        "https://images.unsplash.com/photo-1559056832-8a54d2d3d87a?q=80&w=1200&auto=format&fit=crop"
    },
    {
      name: "Live Resin 1g",
      price: 32.0,
      category: "Concentrates",
      stock: 18,
      image:
        "https://images.unsplash.com/photo-1629450739295-0b7b4a6c1d63?q=80&w=1200&auto=format&fit=crop"
    },

    // Glass
    {
      name: "Beaker Bong 12”",
      price: 64.99,
      category: "Glass",
      stock: 12,
      image:
        "https://images.unsplash.com/photo-1600959907703-125ba1374a12?q=80&w=1200&auto=format&fit=crop"
    },
    {
      name: "Hand Pipe (borosilicate)",
      price: 19.99,
      category: "Glass",
      stock: 26,
      image:
        "https://images.unsplash.com/photo-1609928623421-54f04f4190a4?q=80&w=1200&auto=format&fit=crop"
    },
    {
      name: "Dab Rig + Banger",
      price: 79.99,
      category: "Glass",
      stock: 10,
      image:
        "https://images.unsplash.com/photo-1558976826-1be9e0378d00?q=80&w=1200&auto=format&fit=crop"
    },

    // N2O / Chargers (kitchen/food-use supplies imagery)
    {
      name: "Whip-It 24-Pack Chargers",
      price: 18.99,
      category: "N2O Supplies",
      stock: 50,
      image:
        "https://images.unsplash.com/photo-1599586120429-38d273795f13?q=80&w=1200&auto=format&fit=crop"
    },
    {
      name: "Whip-It 580g Tank",
      price: 98.99,
      category: "N2O Supplies",
      stock: 15,
      image:
        "https://images.unsplash.com/photo-1621860909758-7fb5f8ddd52f?q=80&w=1200&auto=format&fit=crop"
    },
    {
      name: "Cream Brand 640g",
      price: 109.0,
      category: "N2O Supplies",
      stock: 8,
      image:
        "https://images.unsplash.com/photo-1613479626149-13ce8d2d3e90?q=80&w=1200&auto=format&fit=crop"
    },

    // Accessories
    {
      name: "Grinder 4-piece",
      price: 26.0,
      category: "Accessories",
      stock: 28,
      image:
        "https://images.unsplash.com/photo-1613478223719-2c4c7e7d31e9?q=80&w=1200&auto=format&fit=crop"
    },
    {
      name: "Smell-Proof Jar",
      price: 11.0,
      category: "Accessories",
      stock: 40,
      image:
        "https://images.unsplash.com/photo-1519681393784-d120267933ba?q=80&w=1200&auto=format&fit=crop"
    }
  ].map((p) => ({ id: id(), active: true, ...p, image: resolveImg(p.image) }));

  /*******************
   * 5) STATE
   *******************/
  const LS_KEY = "HHD_v5_state";
  const defaultState = () => ({
    shops: [
      {
        id: id(),
        name: "Happy Hippie — Springfield",
        isOpen: true,
        logo: BRAND_ASSETS.logoUrl || BRAND_ASSETS.mascotUrl,
        mascot: BRAND_ASSETS.mascotUrl,
        cashTag: CONFIG.cashTag,
        paymentLink: CONFIG.cardLink,
        ownerPin: "1234",
        products: seedProducts.slice(0, Math.ceil(seedProducts.length / 2))
      },
      {
        id: id(),
        name: "Happy Hippie — Downtown",
        isOpen: true,
        logo:
          BRAND_ASSETS.logoUrl ||
          BRAND_ASSETS.tankBearUrl ||
          BRAND_ASSETS.mascotUrl,
        mascot: BRAND_ASSETS.tankBearUrl || BRAND_ASSETS.mascotUrl,
        cashTag: CONFIG.cashTag,
        paymentLink: CONFIG.cardLink,
        ownerPin: "5678",
        products: seedProducts.slice(Math.ceil(seedProducts.length / 2))
      }
    ],
    orders: [],
    drivers: [{ id: id(), name: "Ace", pin: "4242", active: true }],
    customerHistory: []
  });
  let state = load();

  /*******************
   * 6) HELPERS
   *******************/
  function id() {
    return Math.random().toString(36).slice(2) + Date.now().toString(36);
  }
  function load() {
    const raw = localStorage.getItem(LS_KEY);
    if (!raw) {
      const s = defaultState();
      localStorage.setItem(LS_KEY, JSON.stringify(s));
      return s;
    }
    try {
      return JSON.parse(raw);
    } catch {
      const s = defaultState();
      localStorage.setItem(LS_KEY, JSON.stringify(s));
      return s;
    }
  }
  function save() {
    localStorage.setItem(LS_KEY, JSON.stringify(state));
  }
  const $ = (s) => document.querySelector(s);
  const $$ = (s) => Array.from(document.querySelectorAll(s));
  function money(n) {
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: CONFIG.currency
    }).format(n || 0);
  }
  function toast(msg, ms = 2200) {
    const t = $("#toast");
    if (!t) return;
    t.textContent = msg;
    t.hidden = false;
    setTimeout(() => {
      if (t) t.hidden = true;
    }, ms);
  }
  function openModal(title, render) {
    const mTitle = $("#modalTitle");
    const mBody = $("#modalBody");
    const dlg = $("#modal");
    if (!dlg || !mTitle || !mBody) return;
    mTitle.textContent = title;
    mBody.innerHTML = "";
    dlg.showModal();
    render?.(mBody);
  }
  function closeModal() {
    $("#modal")?.close();
  }
  function escapeHtml(str = "") {
    return str.replace(
      /[&<>"']/g,
      (s) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#039;"
        }[s])
    );
  }

  /*******************
   * 7) THEME
   *******************/
  const root = document.documentElement;
  const btnTheme = $("#themeToggle");
  const savedTheme = localStorage.getItem("theme");
  if (savedTheme) root.setAttribute("data-theme", savedTheme);
  btnTheme?.addEventListener("click", () => {
    const isDark = root.getAttribute("data-theme") === "dark";
    root.setAttribute("data-theme", isDark ? "light" : "dark");
    localStorage.setItem("theme", isDark ? "light" : "dark");
  });

  /*******************
   * 8) BRAND INIT
   *******************/
  const hero = document.querySelector(".hero");
  if (hero && BRAND_ASSETS.tieDyeBgUrl) {
    hero.style.backgroundImage = `url('${BRAND_ASSETS.tieDyeBgUrl}')`;
  }
  $("#brandMark") &&
    ($("#brandMark").src =
      BRAND_ASSETS.logoUrl || BRAND_ASSETS.mascotUrl || FALLBACKS.product);
  $("#brandMascot") &&
    ($("#brandMascot").src = BRAND_ASSETS.mascotUrl || FALLBACKS.product);
  $("#appTitle") && ($("#appTitle").textContent = CONFIG.businessName);
  $("#appTagline") && ($("#appTagline").textContent = CONFIG.tagline);
  $("#heroHeadline") &&
    ($("#heroHeadline").textContent = "Groovy goods, delivered.");

  /* Modal close safety (fix for CodePen timing) */
  $("#modalClose")?.addEventListener("click", () => closeModal());

  /*******************
   * 9) NAV
   *******************/
  $$(".tab").forEach((btn) => {
    btn?.addEventListener("click", () => {
      $$(".tab").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const view = btn.dataset.view;
      showView(view);
    });
  });
  function showView(view) {
    $$(".view").forEach((v) => (v.hidden = true));
    const target = document.getElementById(`view-${view}`);
    if (target) target.hidden = false;
    if (view === "customer") renderCustomer();
    if (view === "shop") renderShopLogin();
  }

  /*******************
   * 10) CUSTOMER
   *******************/
  const customerShopSelect = $("#customerShopSelect");
  const productGrid = $("#productGrid");
  const promoStrip = $("#promoStrip");
  const shopOpenBadge = $("#shopOpenBadge");
  const activeShopLogo = $("#activeShopLogo");
  const activeShopName = $("#activeShopName");

  function getCurrentShop() {
    return (
      state.shops.find((s) => s.id === customerShopSelect?.value) ||
      state.shops[0]
    );
  }

  function renderCustomer() {
    if (customerShopSelect) {
      customerShopSelect.innerHTML = state.shops
        .map((s) => `<option value="${s.id}">${s.name}</option>`)
        .join("");
      if (!customerShopSelect.value && state.shops[0])
        customerShopSelect.value = state.shops[0].id;
    }

    const shop = getCurrentShop();
    if (activeShopLogo)
      activeShopLogo.src =
        shop.logo || BRAND_ASSETS.logoUrl || FALLBACKS.product;
    if (activeShopName) activeShopName.textContent = shop.name;
    if (shopOpenBadge) {
      shopOpenBadge.textContent = shop.isOpen ? "Open" : "Closed";
      shopOpenBadge.className = "badge " + (shop.isOpen ? "" : "warn");
    }

    if (promoStrip) {
      if (BRAND_ASSETS.squarePromoUrl || CONFIG.promoText) {
        promoStrip.hidden = false;
        promoStrip.innerHTML = `
          <div class="row gap wrap">
            ${
              BRAND_ASSETS.squarePromoUrl
                ? `<img src="${BRAND_ASSETS.squarePromoUrl}" alt="Promo" style="height:48px;border-radius:10px">`
                : ""
            }
            <strong>${CONFIG.promoText || ""}</strong>
          </div>`;
      } else {
        promoStrip.hidden = true;
      }
    }

    renderProductGrid(shop);
    renderRecentOrders();

    if (customerShopSelect) {
      customerShopSelect.onchange = () => renderCustomer();
    }
  }

  function renderProductGrid(shop) {
    if (!productGrid) return;
    const products = shop.products.filter((p) => p.active);
    if (products.length === 0) {
      productGrid.innerHTML = `<div class="card"><strong>No active products yet.</strong></div>`;
      return;
    }
    productGrid.innerHTML = products
      .map(
        (p) => `
      <div class="product">
        <img src="${resolveImg(p.image)}" alt="">
        <div class="title">${p.name}</div>
        <div class="meta"><span>${p.category || ""}</span><strong>${money(
          p.price
        )}</strong></div>
        <button class="btn small" data-add="${p.id}">Add to cart</button>
      </div>
    `
      )
      .join("");
    productGrid.querySelectorAll("[data-add]").forEach((btn) => {
      btn?.addEventListener("click", () => {
        const pid = btn.getAttribute("data-add");
        addToCart(shop.id, pid, 1);
      });
    });
  }

  function renderRecentOrders() {
    const card = $("#recentOrdersCard");
    const list = $("#recentOrdersList");
    if (!card || !list) return;
    const items = state.customerHistory.slice(0, 10);
    if (items.length === 0) {
      card.hidden = true;
      return;
    }
    card.hidden = false;
    list.innerHTML = items
      .map(
        (o) => `
      <div class="item">
        <div>
          <div><strong>${o.id}</strong> — ${o.shopName}</div>
          <div class="hint">${new Date(
            o.createdAt
          ).toLocaleString()} • ${o.items
          .map((it) => `${escapeHtml(it.name)} × ${it.qty}`)
          .join(", ")}</div>
        </div>
        <div class="actions"><div><strong>${money(o.total)}</strong></div></div>
      </div>
    `
      )
      .join("");
  }

  /*******************
   * 11) CART
   *******************/
  const cartEl = $("#cart");
  const cartItemsEl = $("#cartItems");
  const cartTotalEl = $("#cartTotal");
  $("#cartClose")?.addEventListener("click", () => {
    if (cartEl) cartEl.hidden = true;
  });
  $("#checkoutBtn")?.addEventListener("click", () => {
    if (cart.length === 0) return toast("Cart is empty");
    const shop = state.shops.find((s) => s.id === cart[0].shopId);
    if (!shop || !shop.isOpen) return toast("Shop is closed");
    showCheckout(shop);
  });

  let cart = [];
  function addToCart(shopId, productId, qty) {
    const shop = state.shops.find((s) => s.id === shopId);
    const product = shop?.products.find((p) => p.id === productId);
    if (!product) return toast("Product not found");
    if (cart.length && cart[0].shopId !== shopId) cart = [];
    const existing = cart.find((l) => l.productId === productId);
    const inCartQty = existing ? existing.qty : 0;
    if (product.stock <= inCartQty) return toast("Not enough stock");
    if (existing) existing.qty += qty;
    else cart.push({ shopId, productId, qty });
    renderCart();
    if (cartEl) cartEl.hidden = false;
    toast(`Added ${product.name}`);
  }
  function renderCart() {
    if (!cartItemsEl || !cartTotalEl) return;
    if (cart.length === 0) {
      cartItemsEl.innerHTML = `<div class="hint">Your cart is empty.</div>`;
      cartTotalEl.textContent = money(0);
      return;
    }
    const shop = state.shops.find((s) => s.id === cart[0].shopId);
    cartItemsEl.innerHTML = cart
      .map((line) => {
        const p = shop?.products.find((pp) => pp.id === line.productId);
        const subtotal = (p?.price || 0) * line.qty;
        return `
        <div class="item">
          <div>
            <div><strong>${p?.name || "Item"}</strong></div>
            <div class="hint">${money(p?.price)} × ${line.qty}</div>
          </div>
          <div class="actions">
            <button class="icon-btn" data-dec="${line.productId}">−</button>
            <button class="icon-btn" data-inc="${line.productId}">+</button>
            <button class="icon-btn" data-rm="${line.productId}">Delete</button>
            <div style="min-width:80px;text-align:right"><strong>${money(
              subtotal
            )}</strong></div>
          </div>
        </div>`;
      })
      .join("");

    cartItemsEl.querySelectorAll("[data-dec]").forEach((b) => {
      b?.addEventListener("click", () => {
        const pid = b.getAttribute("data-dec");
        const ln = cart.find((l) => l.productId === pid);
        if (!ln) return;
        ln.qty = Math.max(0, ln.qty - 1);
        if (ln.qty === 0) cart = cart.filter((l) => l !== ln);
        renderCart();
      });
    });
    cartItemsEl.querySelectorAll("[data-inc]").forEach((b) => {
      b?.addEventListener("click", () => {
        const pid = b.getAttribute("data-inc");
        const ln = cart.find((l) => l.productId === pid);
        if (!ln) return;
        const shop = state.shops.find((s) => s.id === cart[0].shopId);
        const p = shop?.products.find((pp) => pp.id === pid);
        if (p && ln.qty >= p.stock) return toast("No more stock");
        ln.qty += 1;
        renderCart();
      });
    });
    cartItemsEl.querySelectorAll("[data-rm]").forEach((b) => {
      b?.addEventListener("click", () => {
        const pid = b.getAttribute("data-rm");
        cart = cart.filter((l) => l.productId !== pid);
        renderCart();
      });
    });

    cartTotalEl.textContent = money(getCartTotal());
  }
  function getCartTotal() {
    return cart.reduce((sum, ln) => {
      const p = state.shops
        .find((s) => s.id === ln.shopId)
        ?.products.find((pp) => pp.id === ln.productId);
      return sum + (p?.price || 0) * ln.qty;
    }, 0);
  }

  /*******************
   * 12) CHECKOUT (Cash App wired to $dennisc23707 + QR)
   *******************/
  function showCheckout(shop) {
    openModal("Checkout", (el) => {
      el.innerHTML = `
        <div class="grid slim">
          <div class="card">
            <h3>Customer Details</h3>
            <div class="row gap wrap">
              <input id="cusName" placeholder="Full Name (21+)" />
              <input id="cusPhone" placeholder="Phone" />
              <input id="cusAddress" placeholder="Delivery Address" />
            </div>
            <div class="row gap" style="margin-top:6px">
              <label><input id="age21" type="checkbox"> I am 21+ and will present ID</label>
            </div>
          </div>
          <div class="card">
            <h3>Payment</h3>
            <div class="row gap wrap">
              <label><input type="radio" name="pay" value="cashapp" checked> Cash App ($${
                shop.cashTag || CONFIG.cashTag
              })</label>
              <label><input type="radio" name="pay" value="card"> Card (Shop Link)</label>
              <label><input type="radio" name="pay" value="cod"> Pay on Delivery</label>
            </div>
            <div id="payArea" class="item" style="margin-top:10px"></div>
          </div>
        </div>
        <div class="row space" style="margin-top:12px">
          <div class="row gap">
            <img src="${
              shop.mascot || BRAND_ASSETS.mascotUrl || FALLBACKS.product
            }" style="width:40px;height:40px;border-radius:50%;object-fit:cover" alt="">
            <div class="hint">Shop: <strong>${shop.name}</strong></div>
          </div>
          <div><strong>Total: ${money(getCartTotal())}</strong></div>
        </div>
        <div class="row gap" style="margin-top:10px; justify-content:flex-end">
          <button id="btnPlaceOrder" class="btn primary">Place Order</button>
        </div>
      `;

      const payArea = el.querySelector("#payArea");
      function renderPay() {
        const method = el.querySelector('input[name="pay"]:checked')?.value;
        const total = getCartTotal();
        if (method === "cashapp") {
          const tag = shop.cashTag || CONFIG.cashTag;
          const note = encodeURIComponent(
            `Order ${new Date().toISOString().slice(0, 10)}`
          );
          const cashUrl = `https://cash.app/$${encodeURIComponent(
            tag
          )}?amount=${encodeURIComponent(total.toFixed(2))}&note=${note}`;
          const useProvidedQR =
            BRAND_ASSETS.cashAppQrUrl && BRAND_ASSETS.cashAppQrUrl.length > 0;
          const qr = useProvidedQR
            ? `<img src="${BRAND_ASSETS.cashAppQrUrl}" alt="Cash App QR" style="width:220px;height:220px;object-fit:contain;border-radius:12px;background:#fff"/>`
            : `<img src="https://api.qrserver.com/v1/create-qr-code/?size=220x220&data=${encodeURIComponent(
                cashUrl
              )}" alt="Cash App QR" />`;
          payArea.innerHTML = `
            <div>
              <div class="hint">Scan to pay via Cash App ($${tag}) or tap to open:</div>
              <a href="${cashUrl}" target="_blank" class="btn light" style="margin:6px 0">Open Cash App</a>
              <div style="margin-top:8px">${qr}</div>
            </div>`;
        } else if (method === "card") {
          if (shop.paymentLink || CONFIG.cardLink) {
            const url = shop.paymentLink || CONFIG.cardLink;
            payArea.innerHTML = `<div><div class="hint">Pay securely with our processor:</div><a href="${url}" target="_blank" class="btn light">Open Payment Link</a></div>`;
          } else {
            payArea.innerHTML = `<div class="hint">No card link set. Choose Cash App or COD.</div>`;
          }
        } else {
          payArea.innerHTML = `<div class="hint">You will pay at delivery. Please have your ID ready.</div>`;
        }
      }
      renderPay();
      el.querySelectorAll('input[name="pay"]').forEach((r) =>
        r?.addEventListener("change", renderPay)
      );

      el.querySelector("#btnPlaceOrder")?.addEventListener("click", () => {
        const name = el.querySelector("#cusName")?.value.trim();
        const phone = el.querySelector("#cusPhone")?.value.trim();
        const address = el.querySelector("#cusAddress")?.value.trim();
        const is21 = el.querySelector("#age21")?.checked;
        const method =
          el.querySelector('input[name="pay"]:checked')?.value || "cod";
        if (!name || !phone || !address)
          return toast("Fill name, phone, address");
        if (!is21) return toast("Confirm 21+ to proceed");

        // stock check & decrement
        for (const line of cart) {
          const p = state.shops
            .find((s) => s.id === line.shopId)
            ?.products.find((pp) => pp.id === line.productId);
          if (!p || p.stock < line.qty)
            return toast("Stock changed, adjust cart");
        }
        cart.forEach((line) => {
          const p = state.shops
            .find((s) => s.id === line.shopId)
            ?.products.find((pp) => pp.id === line.productId);
          if (p) p.stock -= line.qty;
        });

        const itemsReadable = cart.map((l) => {
          const p = state.shops
            .find((s) => s.id === l.shopId)
            ?.products.find((pp) => pp.id === l.productId);
          return {
            productId: l.productId,
            qty: l.qty,
            name: p?.name || "Item",
            price: p?.price || 0
          };
        });

        const s2 = state.shops.find((s) => s.id === cart[0].shopId);
        const order = {
          id: "ORD-" + Math.random().toString(36).slice(2, 7).toUpperCase(),
          shopId: s2?.id,
          items: itemsReadable.map((x) => ({
            productId: x.productId,
            qty: x.qty
          })),
          total: getCartTotal(),
          status: "placed",
          paymentMethod: method,
          customer: { name, phone, address },
          createdAt: new Date().toISOString(),
          driverId: null
        };
        state.orders.unshift(order);
        state.customerHistory.unshift({
          id: order.id,
          createdAt: order.createdAt,
          total: order.total,
          shopName: s2?.name || "Shop",
          items: itemsReadable
        });
        state.customerHistory = state.customerHistory.slice(0, 10);
        save();
        cart = [];
        renderCart();
        renderCustomer();
        closeModal();
        toast(`Order ${order.id} placed!`);
      });
    });
  }

  /*******************
   * 13) SHOP OWNER
   *******************/
  const ownerShopSelect = $("#ownerShopSelect");
  const ownerPin = $("#ownerPin");
  let currentOwnerShopId = null;

  $("#ownerLoginBtn")?.addEventListener("click", ownerLogin);
  $("#btnOwnerLogout")?.addEventListener("click", ownerLogout);

  function renderShopLogin() {
    if (ownerShopSelect) {
      ownerShopSelect.innerHTML = state.shops
        .map((s) => `<option value="${s.id}">${s.name}</option>`)
        .join("");
    }
    $("#shopLogin") && ($("#shopLogin").hidden = false);
    $("#shopDashboard") && ($("#shopDashboard").hidden = true);
  }
  function ownerLogin() {
    const shopId = ownerShopSelect?.value;
    const pin = ownerPin?.value.trim();
    const shop = state.shops.find((s) => s.id === shopId);
    if (!shop) return toast("Select a shop");
    if (pin !== shop.ownerPin) return toast("Wrong PIN");
    currentOwnerShopId = shopId;
    if (ownerPin) ownerPin.value = "";
    $("#shopLogin") && ($("#shopLogin").hidden = true);
    $("#shopDashboard") && ($("#shopDashboard").hidden = false);
    $("#shopDashTitle") &&
      ($("#shopDashTitle").textContent = `${shop.name} — Dashboard`);
    $("#ownerShopLogo") &&
      ($("#ownerShopLogo").src =
        shop.logo || BRAND_ASSETS.logoUrl || FALLBACKS.product);
    renderOwnerProducts();
    renderOwnerOrders();
  }
  function ownerLogout() {
    currentOwnerShopId = null;
    $("#shopLogin") && ($("#shopLogin").hidden = true);
    $("#shopDashboard") && ($("#shopDashboard").hidden = true);
  }

  function renderOwnerProducts() {
    const shop = state.shops.find((s) => s.id === currentOwnerShopId);
    const wrap = $("#ownerProducts");
    if (!wrap || !shop) {
      if (wrap) wrap.innerHTML = "";
      return;
    }
    if (shop.products.length === 0) {
      wrap.innerHTML = `<div class="card"><div class="hint">No products yet. Click “+ Product”.</div></div>`;
      return;
    }
    wrap.innerHTML = shop.products
      .map(
        (p) => `
      <div class="product">
        <img src="${resolveImg(p.image)}" alt="">
        <div class="title">${p.name}</div>
        <div class="meta"><span>${p.category || ""}</span><strong>${money(
          p.price
        )}</strong></div>
        <div class="row gap">
          <span class="badge ${p.active ? "" : "warn"}">${
          p.active ? "Active" : "Hidden"
        }</span>
          <span class="badge ${p.stock > 0 ? "" : "warn"}">${
          p.stock > 0 ? "Stock " + p.stock : "Out"
        }</span>
        </div>
        <div class="row gap" style="margin-top:6px">
          <button class="btn small light" data-edit="${p.id}">Edit</button>
          <button class="btn small danger" data-del="${p.id}">Delete</button>
        </div>
      </div>
    `
      )
      .join("");

    wrap
      .querySelectorAll("[data-edit]")
      .forEach((b) =>
        b?.addEventListener("click", () =>
          editProduct(b.getAttribute("data-edit"))
        )
      );
    wrap.querySelectorAll("[data-del]").forEach((b) => {
      b?.addEventListener("click", () => {
        const pid = b.getAttribute("data-del");
        shop.products = shop.products.filter((p) => p.id !== pid);
        save();
        renderOwnerProducts();
        toast("Deleted");
      });
    });
  }

  $("#btnAddProduct")?.addEventListener("click", () => editProduct(null));

  function editProduct(productId) {
    const shop = state.shops.find((s) => s.id === currentOwnerShopId);
    if (!shop) return;
    const p = shop.products.find((pp) => pp.id === productId) || {
      id: id(),
      name: "",
      price: 0,
      image: "",
      category: "",
      stock: 0,
      active: true
    };
    openModal(p?.name ? "Edit Product" : "New Product", (el) => {
      el.innerHTML = `
        <div class="grid slim">
          <div class="card">
            <div class="row gap wrap">
              <input id="pName" placeholder="Name" value="${escapeHtml(
                p.name
              )}" />
              <input id="pPrice" type="number" step="0.01" placeholder="Price" value="${
                p.price
              }" />
              <input id="pCategory" placeholder="Category" value="${escapeHtml(
                p.category || ""
              )}" />
              <input id="pStock" type="number" placeholder="Stock" value="${
                p.stock
              }" />
            </div>
            <input id="pImage" placeholder="Image URL" value="${escapeHtml(
              p.image || ""
            )}" style="margin-top:8px" />
            <div class="row gap" style="margin-top:8px">
              <label><input id="pActive" type="checkbox" ${
                p.active ? "checked" : ""
              }> Active</label>
            </div>
          </div>
          <div class="card">
            <h3>Preview</h3>
            <div class="product">
              <img id="previewImg" src="${resolveImg(p.image)}">
              <div class="title" id="previewName">${
                escapeHtml(p.name) || "Name"
              }</div>
              <div class="meta"><span id="previewCat">${escapeHtml(
                p.category || ""
              )}</span><strong id="previewPrice">${money(
        p.price || 0
      )}</strong></div>
            </div>
          </div>
        </div>
        <div class="row gap" style="justify-content:flex-end; margin-top:10px">
          <button id="btnSaveProduct" class="btn primary">Save</button>
        </div>
      `;
      const iName = el.querySelector("#pName");
      const iPrice = el.querySelector("#pPrice");
      const iCat = el.querySelector("#pCategory");
      const iImg = el.querySelector("#pImage");
      [iName, iPrice, iCat, iImg].forEach((inp) =>
        inp?.addEventListener("input", () => {
          el.querySelector("#previewName").textContent = iName?.value || "Name";
          el.querySelector("#previewPrice").textContent = money(
            parseFloat(iPrice?.value || "0")
          );
          el.querySelector("#previewCat").textContent = iCat?.value || "";
          el.querySelector("#previewImg").src = resolveImg(iImg?.value);
        })
      );
      el.querySelector("#btnSaveProduct")?.addEventListener("click", () => {
        const data = {
          id: p.id || id(),
          name: iName?.value.trim(),
          price: parseFloat(iPrice?.value || "0"),
          category: iCat?.value.trim(),
          image: resolveImg(iImg?.value),
          stock: parseInt(el.querySelector("#pStock")?.value || "0"),
          active: el.querySelector("#pActive")?.checked
        };
        if (!data.name) return toast("Name required");
        const existing = shop.products.find((x) => x.id === data.id);
        if (existing) {
          Object.assign(existing, data);
        } else {
          shop.products.unshift(data);
        }
        save();
        closeModal();
        renderOwnerProducts();
        toast("Saved");
      });
    });
  }

  function renderOwnerOrders() {
    const shop = state.shops.find((s) => s.id === currentOwnerShopId);
    const wrap = $("#ownerOrders");
    if (!wrap || !shop) return;
    const list = state.orders.filter((o) => o.shopId === shop.id);
    if (list.length === 0) {
      wrap.innerHTML = `<div class="hint">No orders yet.</div>`;
      return;
    }
    wrap.innerHTML = list
      .map((o) => {
        return `
        <div class="item">
          <div>
            <div><strong>${o.id}</strong> — <span class="badge">${
          o.status
        }</span></div>
            <div class="hint">${o.customer.name} • ${o.customer.phone} • ${
          o.customer.address
        }</div>
            <div class="hint">Payment: ${o.paymentMethod.toUpperCase()} • ${new Date(
          o.createdAt
        ).toLocaleString()}</div>
            <div class="hint">Items: ${o.items
              .map((it) => {
                const p = shop.products.find((pp) => pp.id === it.productId);
                return `${p?.name || "Item"} × ${it.qty}`;
              })
              .join(", ")}</div>
          </div>
          <div class="actions">
            ${statusButtons(o.status)
              .map(
                (s) =>
                  `<button class="btn small light" data-status="${
                    o.id
                  }:${s}">${labelStatus(s)}</button>`
              )
              .join("")}
          </div>
        </div>
      `;
      })
      .join("");

    wrap.querySelectorAll("[data-status]").forEach((b) => {
      b?.addEventListener("click", () => {
        const [oid, next] = (b.getAttribute("data-status") || "").split(":");
        const order = state.orders.find((x) => x.id === oid);
        if (order) {
          order.status = next;
          save();
          renderOwnerOrders();
          toast(`Order ${oid} → ${next}`);
        }
      });
    });
  }
  function statusButtons(current) {
    const flow = ["placed", "accepted", "out_for_delivery", "delivered"];
    const idx = flow.indexOf(current);
    if (idx === -1) return [];
    if (idx < flow.length - 1) return [flow[idx + 1]];
    return [];
  }
  function labelStatus(s) {
    return (
      {
        placed: "Accept",
        accepted: "Send Out",
        out_for_delivery: "Delivered",
        delivered: "Delivered"
      }[s] || s
    );
  }

  /*******************
   * 14) DRIVER
   *******************/
  let currentDriverId = null;
  $("#driverLoginBtn")?.addEventListener("click", () => {
    const name = $("#driverName")?.value.trim();
    const pin = $("#driverPin")?.value.trim();
    if (!name || !pin) return toast("Enter name & PIN");
    const drv = state.drivers.find(
      (d) =>
        d.name.toLowerCase() === name.toLowerCase() && d.pin === pin && d.active
    );
    if (!drv) return toast("Driver not found or wrong PIN");
    currentDriverId = drv.id;
    if ($("#driverName")) $("#driverName").value = "";
    if ($("#driverPin")) $("#driverPin").value = "";
    $("#driverLogin") && ($("#driverLogin").hidden = true);
    $("#driverDash") && ($("#driverDash").hidden = false);
    $("#driverDashTitle") &&
      ($("#driverDashTitle").textContent = `Driver — ${drv.name}`);
    renderDriverOrders();
  });
  $("#btnDriverLogout")?.addEventListener("click", () => {
    currentDriverId = null;
    $("#driverLogin") && ($("#driverLogin").hidden = false);
    $("#driverDash") && ($("#driverDash").hidden = true);
  });

  function renderDriverOrders() {
    const wrap = $("#driverOrders");
    if (!wrap) return;
    const mine = state.orders.filter((o) =>
      ["accepted", "out_for_delivery", "placed"].includes(o.status)
    );
    if (mine.length === 0) {
      wrap.innerHTML = `<div class="hint">No orders right now.</div>`;
      return;
    }
    wrap.innerHTML = mine
      .map((o) => {
        const shop = state.shops.find((s) => s.id === o.shopId);
        const assigned = o.driverId
          ? state.drivers.find((d) => d.id === o.driverId)?.name
          : "Unassigned";
        const canClaim = !o.driverId;
        const isMine = o.driverId === currentDriverId;
        return `
        <div class="item">
          <div>
            <div><strong>${o.id}</strong> — ${shop?.name || "Shop"}</div>
            <div class="hint">${o.customer.name} • ${o.customer.phone} • ${
          o.customer.address
        }</div>
            <div class="hint">Status: ${o.status} • Driver: ${assigned}</div>
            <div class="hint">Total: ${money(o.total)}</div>
          </div>
          <div class="actions">
            ${
              canClaim
                ? `<button class="btn small" data-claim="${o.id}">Claim</button>`
                : ""
            }
            ${
              isMine && o.status === "accepted"
                ? `<button class="btn small" data-go="${o.id}">Start Delivery</button>`
                : ""
            }
            ${
              isMine && o.status === "out_for_delivery"
                ? `<button class="btn small" data-done="${o.id}">Delivered</button>`
                : ""
            }
          </div>
        </div>
      `;
      })
      .join("");

    wrap.querySelectorAll("[data-claim]").forEach((b) => {
      b?.addEventListener("click", () => {
        const o = state.orders.find(
          (x) => x.id === b.getAttribute("data-claim")
        );
        if (!o) return;
        o.driverId = currentDriverId;
        if (o.status === "placed") o.status = "accepted";
        save();
        renderDriverOrders();
        toast(`Claimed ${o.id}`);
      });
    });
    wrap.querySelectorAll("[data-go]").forEach((b) => {
      b?.addEventListener("click", () => {
        const o = state.orders.find((x) => x.id === b.getAttribute("data-go"));
        if (!o) return;
        o.status = "out_for_delivery";
        save();
        renderDriverOrders();
        toast(`On the way: ${o.id}`);
      });
    });
    wrap.querySelectorAll("[data-done]").forEach((b) => {
      b?.addEventListener("click", () => {
        const o = state.orders.find(
          (x) => x.id === b.getAttribute("data-done")
        );
        if (!o) return;
        o.status = "delivered";
        save();
        renderDriverOrders();
        toast(`Delivered: ${o.id}`);
      });
    });
  }

  /*******************
   * 15) ADMIN
   *******************/
  $("#adminLoginBtn")?.addEventListener("click", () => {
    if ($("#adminPin")?.value.trim() !== CONFIG.adminPin)
      return toast("Wrong admin PIN");
    if ($("#adminPin")) $("#adminPin").value = "";
    $("#adminLogin") && ($("#adminLogin").hidden = true);
    $("#adminDash") && ($("#adminDash").hidden = false);
    renderAdmin();
  });
  $("#btnAdminLogout")?.addEventListener("click", () => {
    $("#adminLogin") && ($("#adminLogin").hidden = false);
    $("#adminDash") && ($("#adminDash").hidden = true);
  });

  $("#btnNewShop")?.addEventListener("click", () => {
    openModal("New Shop", (el) => {
      el.innerHTML = `
        <div class="row gap wrap">
          <input id="nName" placeholder="Shop Name" />
          <input id="nLogo" placeholder="Logo URL (optional)" />
          <input id="nMasc" placeholder="Mascot URL (optional)" />
          <input id="nPin" placeholder="Owner PIN" />
        </div>
        <div class="row gap" style="margin-top:10px; justify-content:flex-end">
          <button id="nCreate" class="btn">Create</button>
        </div>
      `;
      el.querySelector("#nCreate")?.addEventListener("click", () => {
        const name = el.querySelector("#nName")?.value.trim();
        const logo =
          el.querySelector("#nLogo")?.value.trim() ||
          BRAND_ASSETS.logoUrl ||
          FALLBACKS.product;
        const masc =
          el.querySelector("#nMasc")?.value.trim() ||
          BRAND_ASSETS.mascotUrl ||
          FALLBACKS.product;
        const pin = el.querySelector("#nPin")?.value.trim() || "0000";
        if (!name) return toast("Name required");
        state.shops.push({
          id: id(),
          name,
          isOpen: true,
          logo,
          mascot: masc,
          cashTag: CONFIG.cashTag,
          paymentLink: CONFIG.cardLink,
          ownerPin: pin,
          products: []
        });
        save();
        closeModal();
        renderAdmin();
        renderCustomer();
        toast("Shop created");
      });
    });
  });

  $("#btnExport")?.addEventListener("click", () => {
    if ($("#backupArea"))
      $("#backupArea").value = JSON.stringify(state, null, 2);
    toast("Data exported below");
  });
  $("#btnImport")?.addEventListener("click", () => {
    try {
      const txt = $("#backupArea")?.value;
      if (!txt) return toast("Paste JSON first");
      state = JSON.parse(txt);
      save();
      renderAdmin();
      renderCustomer();
      toast("Imported");
    } catch {
      toast("Invalid JSON");
    }
  });

  function renderAdmin() {
    const shopsEl = $("#adminShops");
    const ordersEl = $("#adminOrders");
    const driversEl = $("#adminDrivers");
    if (shopsEl) {
      shopsEl.innerHTML = state.shops
        .map(
          (s) => `
        <div class="item">
          <div class="row gap">
            <img src="${
              s.logo || BRAND_ASSETS.logoUrl || FALLBACKS.product
            }" class="shop-logo" alt="">
            <div>
              <div><strong>${s.name}</strong> — <span class="badge ${
            s.isOpen ? "" : "warn"
          }">${s.isOpen ? "Open" : "Closed"}</span></div>
              <div class="hint">CashTag: $${s.cashTag || "—"} • Card Link: ${
            s.paymentLink ? "✓" : "—"
          }</div>
            </div>
          </div>
          <div class="actions">
            <button class="btn small light" data-impersonate="${
              s.id
            }">Impersonate Owner</button>
            <button class="btn small light" data-toggle="${s.id}">${
            s.isOpen ? "Close" : "Open"
          }</button>
            <button class="btn small danger" data-delshop="${
              s.id
            }">Delete</button>
          </div>
        </div>
      `
        )
        .join("");

      shopsEl.querySelectorAll("[data-toggle]").forEach((b) => {
        b?.addEventListener("click", () => {
          const s = state.shops.find(
            (x) => x.id === b.getAttribute("data-toggle")
          );
          if (!s) return;
          s.isOpen = !s.isOpen;
          save();
          renderAdmin();
          renderCustomer();
        });
      });
      shopsEl.querySelectorAll("[data-delshop]").forEach((b) => {
        b?.addEventListener("click", () => {
          const idd = b.getAttribute("data-delshop");
          if (!confirm("Delete this shop?")) return;
          state.shops = state.shops.filter((x) => x.id !== idd);
          state.orders = state.orders.filter((o) => o.shopId !== idd);
          save();
          renderAdmin();
          renderCustomer();
        });
      });
      shopsEl.querySelectorAll("[data-impersonate]").forEach((b) => {
        b?.addEventListener("click", () => {
          currentOwnerShopId = b.getAttribute("data-impersonate");
          document.querySelector(".tab[data-view='shop']")?.click();
          $("#shopLogin") && ($("#shopLogin").hidden = true);
          $("#shopDashboard") && ($("#shopDashboard").hidden = false);
          const sh = state.shops.find((s) => s.id === currentOwnerShopId);
          $("#shopDashTitle") &&
            ($("#shopDashTitle").textContent = `${
              sh?.name || "Shop"
            } — Dashboard (Impersonated)`);
          $("#ownerShopLogo") &&
            ($("#ownerShopLogo").src =
              sh?.logo || BRAND_ASSETS.logoUrl || FALLBACKS.product);
          renderOwnerProducts();
          renderOwnerOrders();
          toast("Impersonating owner");
        });
      });
    }

    if (ordersEl) {
      ordersEl.innerHTML =
        state.orders
          .map((o) => {
            const shop = state.shops.find((s) => s.id === o.shopId);
            return `
          <div class="item">
            <div>
              <div><strong>${o.id}</strong> — ${
              shop?.name || "Shop"
            } — <span class="badge">${o.status}</span></div>
              <div class="hint">${o.customer.name} • ${o.customer.phone} • ${
              o.customer.address
            }</div>
              <div class="hint">Payment: ${o.paymentMethod} • ${new Date(
              o.createdAt
            ).toLocaleString()} • Total: ${money(o.total)}</div>
            </div>
            <div class="actions">
              <button class="btn small light" data-cancel="${
                o.id
              }">Cancel</button>
            </div>
          </div>
        `;
          })
          .join("") || `<div class="hint">No orders yet.</div>`;

      ordersEl.querySelectorAll("[data-cancel]").forEach((b) => {
        b?.addEventListener("click", () => {
          const o = state.orders.find(
            (x) => x.id === b.getAttribute("data-cancel")
          );
          if (o) {
            o.status = "canceled";
            save();
            renderAdmin();
            toast(`Canceled ${o.id}`);
          }
        });
      });
    }

    if (driversEl) {
      driversEl.innerHTML =
        state.drivers
          .map(
            (d) => `
        <div class="item">
          <div>
            <div><strong>${d.name}</strong> — <span class="badge ${
              d.active ? "" : "warn"
            }">${d.active ? "Active" : "Inactive"}</span></div>
            <div class="hint">PIN: ${d.pin}</div>
          </div>
          <div class="actions">
            <button class="btn small light" data-toggle-driver="${d.id}">${
              d.active ? "Deactivate" : "Activate"
            }</button>
            <button class="btn small" data-edit-driver="${d.id}">Edit</button>
            <button class="btn small danger" data-del-driver="${
              d.id
            }">Delete</button>
          </div>
        </div>
      `
          )
          .join("") +
        `
        <div class="row gap" style="margin-top:8px">
          <input id="newDrvName" placeholder="Driver Name" />
          <input id="newDrvPin" placeholder="Driver PIN" />
          <button id="addDriver" class="btn">Add Driver</button>
        </div>
      `;

      $("#addDriver")?.addEventListener("click", () => {
        const name = $("#newDrvName")?.value.trim();
        const pin = $("#newDrvPin")?.value.trim();
        if (!name || !pin) return toast("Enter name & PIN");
        state.drivers.push({ id: id(), name, pin, active: true });
        save();
        renderAdmin();
        toast("Driver added");
      });

      driversEl.querySelectorAll("[data-toggle-driver]").forEach((b) => {
        b?.addEventListener("click", () => {
          const d = state.drivers.find(
            (x) => x.id === b.getAttribute("data-toggle-driver")
          );
          if (!d) return;
          d.active = !d.active;
          save();
          renderAdmin();
        });
      });
      driversEl.querySelectorAll("[data-edit-driver]").forEach((b) => {
        b?.addEventListener("click", () => {
          const d = state.drivers.find(
            (x) => x.id === b.getAttribute("data-edit-driver")
          );
          if (!d) return;
          openModal("Edit Driver", (el) => {
            el.innerHTML = `
              <div class="row gap wrap">
                <input id="drvName" value="${escapeHtml(d.name)}" />
                <input id="drvPin" value="${escapeHtml(d.pin)}" />
              </div>
              <div class="row gap" style="justify-content:flex-end;margin-top:10px">
                <button id="saveDrv" class="btn">Save</button>
              </div>
            `;
            el.querySelector("#saveDrv")?.addEventListener("click", () => {
              d.name = el.querySelector("#drvName")?.value.trim() || d.name;
              d.pin = el.querySelector("#drvPin")?.value.trim() || d.pin;
              save();
              closeModal();
              renderAdmin();
              toast("Saved");
            });
          });
        });
      });
      driversEl.querySelectorAll("[data-del-driver]").forEach((b) => {
        b?.addEventListener("click", () => {
          const idd = b.getAttribute("data-del-driver");
          state.drivers = state.drivers.filter((x) => x.id !== idd);
          state.orders.forEach((o) => {
            if (o.driverId === idd) o.driverId = null;
          });
          save();
          renderAdmin();
        });
      });
    }
  }

  /*******************
   * 16) START
   *******************/
  showView("customer");
  renderCart();
});
