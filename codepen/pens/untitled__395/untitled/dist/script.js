// Happy Hippie Deliveries v3.0 — JS

document.addEventListener('DOMContentLoaded', () => {

  // ====== BRAND / CONFIG ======

  const BRAND_ASSETS = {

    mascotUrl: "https://images.unsplash.com/photo-1592861956120-e524fc739696?q=80&w=1200&auto=format&fit=crop",

    logoUrl:   "https://images.unsplash.com/photo-1603354350317-6f7aaa5911c5?q=80&w=1200&auto=format&fit=crop",

    tieDyeBgUrl: "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?q=80&w=1600&auto=format&fit=crop",

    squarePromoUrl: "https://images.unsplash.com/photo-1545239351-1141bd82e8a6?q=80&w=800&auto=format&fit=crop",

    cashAppQrUrl: "" // if you have a hosted QR; else we generate QR dynamically

  };

  const CONFIG = {

    businessName: "Happy Hippie Deliveries",

    tagline: "What you want, when you want it!",

    adminPin: "HHD-ADMIN-420",

    currency: "USD",

    promoText: "FREE GRAM on first order! Use code HIPPY10."

  };

  const DEFAULT_GLOBAL = {

    cashTag: "dennisc23707",

    cardLink: "",

    cryptoEnabled: false,

    cryptoDiscountPct: 10,

    guides: { owner:"", customer:"", driver:"", payments:"", crypto:"" }

  };

  const FALLBACKS = {

    product: "https://images.unsplash.com/photo-1556227701-61de8c8aa8df?q=80&w=1200&auto=format&fit=crop"

  };

  // ====== UTIL ======

  const $  = s => document.querySelector(s);

  const $$ = s => Array.from(document.querySelectorAll(s));

  const uid = () => Math.random().toString(36).slice(2) + Date.now().toString(36);

  const money = n => new Intl.NumberFormat("en-US",{style:"currency",currency:CONFIG.currency}).format(Number(n)||0);

  const escapeHtml = (str="") => str.replace(/[&<>"']/g, s=>({ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"}[s]));

  const toast = (msg, ms=2200) => { const t=$("#toast"); if(!t) return; t.textContent=msg; t.hidden=false; setTimeout(()=> t.hidden=true, ms); };

  const resolveImg = (url, fb=FALLBACKS.product) => url || fb;

  // Debounce helper (search)

  function debounce(fn, wait=200){ let t; return (...args)=>{ clearTimeout(t); t=setTimeout(()=>fn(...args), wait); }; }

  // ====== STATE & MIGRATION ======

  const LS_KEY = "HHD_v3_state";

  const LEGACY_KEY = "HHD_v62_state";

  const seedProducts = [

    { name:"House Pre-Roll 1g",      price:9.00,  category:"Pre-Rolls",  stock:60, image:"https://images.unsplash.com/photo-1563201515-adbe35c669c5?q=80&w=1200&auto=format&fit=crop" },

    { name:"Pre-Roll 3-Pack",        price:24.00, category:"Pre-Rolls",  stock:40, image:"https://images.unsplash.com/photo-1620219400975-84f43191d459?q=80&w=1200&auto=format&fit=crop" },

    { name:"Cones 109mm (bulk)",     price:12.00, category:"Pre-Rolls",  stock:25, image:"https://images.unsplash.com/photo-1519414442781-fbd745c5b497?q=80&w=1200&auto=format&fit=crop" },

    { name:"Top-Shelf Flower (⅛oz)", price:35.00, category:"Flower",     stock:30, image:"https://images.unsplash.com/photo-1547496502-affa22d38842?q=80&w=1200&auto=format&fit=crop" },

    { name:"Exotic Flower (⅛oz)",    price:45.00, category:"Flower",     stock:20, image:"https://images.unsplash.com/photo-1511664013-df7f8cfb6062?q=80&w=1200&auto=format&fit=crop" },

    { name:"Shatter 1g",             price:25.00, category:"Concentrates", stock:22, image:"https://images.unsplash.com/photo-1559056832-8a54d2d3d87a?q=80&w=1200&auto=format&fit=crop" },

    { name:"Live Resin 1g",          price:32.00, category:"Concentrates", stock:18, image:"https://images.unsplash.com/photo-1629450739295-0b7b4a6c1d63?q=80&w=1200&auto=format&fit=crop" },

    { name:"Beaker Bong 12”",        price:64.99, category:"Glass",      stock:12, image:"https://images.unsplash.com/photo-1600959907703-125ba1374a12?q=80&w=1200&auto=format&fit=crop" },

    { name:"Hand Pipe (borosilicate)", price:19.99, category:"Glass",    stock:26, image:"https://images.unsplash.com/photo-1609928623421-54f04f4190a4?q=80&w=1200&auto=format&fit=crop" },

    { name:"Dab Rig + Banger",       price:79.99, category:"Glass",      stock:10, image:"https://images.unsplash.com/photo-1558976826-1be9e0378d00?q=80&w=1200&auto=format&fit=crop" },

    { name:"Whip-It 24-Pack Chargers", price:18.99, category:"N2O Supplies", stock:50, image:"https://images.unsplash.com/photo-1599586120429-38d273795f13?q=80&w=1200&auto=format&fit=crop" },

    { name:"Whip-It 580g Tank",        price:98.99, category:"N2O Supplies", stock:15, image:"https://images.unsplash.com/photo-1621860909758-7fb5f8ddd52f?q=80&w=1200&auto=format&fit=crop" },

    { name:"Cream Brand 640g",         price:109.00, category:"N2O Supplies", stock:8, image:"https://images.unsplash.com/photo-1613479626149-13ce8d2d3e90?q=80&w=1200&auto=format&fit=crop" },

    { name:"Grinder 4-piece",        price:26.00, category:"Accessories", stock:28, image:"https://images.unsplash.com/photo-1613478223719-2c4c7e7d31e9?q=80&w=1200&auto=format&fit=crop" },

    { name:"Smell-Proof Jar",        price:11.00, category:"Accessories", stock:40, image:"https://images.unsplash.com/photo-1519681393784-d120267933ba?q=80&w=1200&auto=format&fit=crop" },

  ].map(p => ({ id:uid(), active:true, ...p, image: resolveImg(p.image) }));

  function defaultState(){

    return {

      version: "3.0.0",

      global: { ...DEFAULT_GLOBAL },

      shops: [

        { id:uid(), name:"Happy Hippie — Springfield", isOpen:true, logo:BRAND_ASSETS.logoUrl, mascot:BRAND_ASSETS.mascotUrl, cashTag:DEFAULT_GLOBAL.cashTag, paymentLink:"", ownerPin:"1234", products: seedProducts.slice(0, Math.ceil(seedProducts.length/2)) },

        { id:uid(), name:"Happy Hippie — Downtown",   isOpen:true, logo:BRAND_ASSETS.logoUrl, mascot:BRAND_ASSETS.mascotUrl, cashTag:DEFAULT_GLOBAL.cashTag, paymentLink:"", ownerPin:"5678", products: seedProducts.slice(Math.ceil(seedProducts.length/2)) }

      ],

      orders: [],

      drivers: [{ id:uid(), name:"Ace", pin:"4242", active:true }],

      customerHistory: []

    };

  }

  function migrateIfNeeded(){

    const v3 = localStorage.getItem(LS_KEY);

    if(v3) return JSON.parse(v3);

    const legacy = localStorage.getItem(LEGACY_KEY);

    if(legacy){

      try {

        const old = JSON.parse(legacy);

        const migrated = { version:"3.0.0", ...old }; // shallow promote

        localStorage.setItem(LS_KEY, JSON.stringify(migrated));

        return migrated;

      } catch { /* ignore */ }

    }

    const fresh = defaultState();

    localStorage.setItem(LS_KEY, JSON.stringify(fresh));

    return fresh;

  }

  let state = migrateIfNeeded();

  const save = () => localStorage.setItem(LS_KEY, JSON.stringify(state));

  // ====== THEME & BRAND INIT ======

  const root=document.documentElement;

  const savedTheme = localStorage.getItem("theme");

  if(savedTheme) root.setAttribute("data-theme", savedTheme);

  $("#themeToggle")?.addEventListener("click", ()=>{

    const now = root.getAttribute("data-theme")==="light" ? "dark" : "light";

    root.setAttribute("data-theme", now);

    localStorage.setItem("theme", now);

    $("#themeToggle").setAttribute("aria-pressed", now==="dark" ? "true" : "false");

  });

  if (BRAND_ASSETS.tieDyeBgUrl) { const hero=$(".hero"); if(hero) hero.style.backgroundImage = `url('${BRAND_ASSETS.tieDyeBgUrl}')`; }

  $("#brandMark") && ($("#brandMark").src = BRAND_ASSETS.logoUrl || BRAND_ASSETS.mascotUrl || FALLBACKS.product);

  $("#brandMascot") && ($("#brandMascot").src = BRAND_ASSETS.mascotUrl || FALLBACKS.product);

  $("#appTitle") && ($("#appTitle").textContent = CONFIG.businessName);

  $("#appTagline") && ($("#appTagline").textContent = CONFIG.tagline);

  $("#heroHeadline") && ($("#heroHeadline").textContent = "Groovy goods, delivered.");

  $("#modalClose")?.addEventListener("click", ()=> $("#modal")?.close());

  // ====== NAV / TABS ======

  $$(".tab").forEach((btn,i)=>{

    btn.addEventListener("click", ()=>{

      $$(".tab").forEach(b=>{ b.classList.remove("active"); b.setAttribute("aria-selected","false"); b.tabIndex = -1; });

      btn.classList.add("active"); btn.setAttribute("aria-selected","true"); btn.tabIndex = 0;

      showView(btn.dataset.view);

      btn.focus();

    });

    // keyboard friendly

    btn.addEventListener("keydown", e=>{

      if(e.key==="ArrowRight" || e.key==="ArrowLeft"){

        e.preventDefault();

        const tabs = $$(".tab");

        const dir = e.key==="ArrowRight" ? 1 : -1;

        const next = (i + dir + tabs.length) % tabs.length;

        tabs[next].click();

      }

    });

  });

  $$(".top-actions .btn[data-jump]").forEach(b=> b.addEventListener("click", ()=> {

    const v=b.getAttribute("data-jump"); document.querySelector(`.tab[data-view="${v}"]`)?.click();

    window.scrollTo({ top:0, behavior:"smooth" });

  }));

  function showView(view){

    $$(".view").forEach(v=>v.hidden=true);

    const target = document.getElementById(`view-${view}`);

    if(target) target.hidden=false;

    if(view==="customer") renderCustomer();

    if(view==="shop") renderShopLogin();

    if(view==="driver") renderDriverLogin();

    if(view==="admin") renderAdminLogin();

    if(view==="help") renderHelp();

  }

  // ====== CRYPTO CHIP ======

  function syncCryptoChip(){

    const chip = $("#cryptoChip");

    if(!chip) return;

    chip.style.display = state.global.cryptoEnabled ? "none" : "inline-flex";

  }

  syncCryptoChip();

  // ====== CUSTOMER ======

  const customerShopSelect = $("#customerShopSelect");

  const filterCategory = $("#filterCategory");

  const searchInput = $("#searchInput");

  const productGrid = $("#productGrid");

  const productSkeleton = $("#productSkeleton");

  const promoStrip = $("#promoStrip");

  const shopOpenBadge = $("#shopOpenBadge");

  const activeShopLogo = $("#activeShopLogo");

  const activeShopName = $("#activeShopName");

  const openCartBtn = $("#openCartBtn");

  function currentShop(){ return state.shops.find(s=>s.id===customerShopSelect?.value) || state.shops[0]; }

  function buildSkeleton(){

    if(!productSkeleton) return;

    productSkeleton.innerHTML = Array.from({length:8}).map(()=>`

      <div class="product">

        <div class="skel" style="height:160px"></div>

        <div class="skel" style="height:16px;margin-top:10px;width:70%"></div>

        <div class="skel" style="height:16px;margin-top:8px;width:50%"></div>

      </div>`).join("");

  }

  function renderCustomer(){

    // initial select options

    if(customerShopSelect){

      customerShopSelect.innerHTML = state.shops.map(s=>`<option value="${s.id}">${escapeHtml(s.name)}</option>`).join("");

      if(!customerShopSelect.value && state.shops[0]) customerShopSelect.value = state.shops[0].id;

      customerShopSelect.onchange = ()=> { buildSkeleton(); renderCustomer(); };

    }

    const shop = currentShop();

    if(activeShopLogo) activeShopLogo.src = shop.logo || BRAND_ASSETS.logoUrl || FALLBACKS.product;

    if(activeShopName) activeShopName.textContent = shop.name;

    if(shopOpenBadge){

      shopOpenBadge.textContent = shop.isOpen ? "Open" : "Closed";

      shopOpenBadge.className = "badge " + (shop.isOpen ? "" : "warn");

    }

    if(promoStrip){

      if(BRAND_ASSETS.squarePromoUrl || CONFIG.promoText){

        promoStrip.hidden=false;

        promoStrip.innerHTML = `

          <img src="${BRAND_ASSETS.squarePromoUrl}" alt="Promo" style="height:48px;border-radius:10px">

          <strong>${escapeHtml(CONFIG.promoText)}</strong>`;

      } else { promoStrip.hidden=true; }

    }

    // categories

    const cats = Array.from(new Set((shop.products||[]).map(p=>p.category).filter(Boolean))).sort();

    if(filterCategory){

      const cur = filterCategory.value;

      filterCategory.innerHTML = `<option value="">All</option>` + cats.map(c=>`<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`).join("");

      if(cur) filterCategory.value = cur; // preserve

    }

    // render list

    buildSkeleton();

    setTimeout(()=>{ renderProductGrid(shop); }, 150); // small delay to feel snappy

  }

  if(filterCategory) filterCategory.addEventListener("change", ()=> renderProductGrid(currentShop()));

  if(searchInput) searchInput.addEventListener("input", debounce(()=> renderProductGrid(currentShop()), 200));

  openCartBtn?.addEventListener("click", ()=> { $("#cart").hidden=false; });

  function renderProductGrid(shop){

    if(!productGrid) return;

    const term = (searchInput?.value||"").toLowerCase().trim();

    const cat = (filterCategory?.value||"").toLowerCase().trim();

    const products = (shop.products||[])

      .filter(p=>p.active)

      .filter(p => !cat || (p.category||"").toLowerCase()===cat)

      .filter(p => !term || (p.name||"").toLowerCase().includes(term) || (p.category||"").toLowerCase().includes(term));

    if(products.length===0){

      productGrid.innerHTML = `<div class="card"><strong>No products match your filters.</strong></div>`;

      productSkeleton.innerHTML = "";

      return;

    }

    productGrid.innerHTML = products.map(p=>`

      <div class="product">

        <img loading="lazy" src="${resolveImg(p.image)}" alt="${escapeHtml(p.name)}">

        <div class="title">${escapeHtml(p.name)}</div>

        <div class="meta"><span>${escapeHtml(p.category||'')}</span><strong>${money(p.price)}</strong></div>

        <button class="btn small" data-add="${p.id}" aria-label="Add ${escapeHtml(p.name)} to cart">Add to cart</button>

      </div>`).join("");

    productSkeleton.innerHTML = "";

    productGrid.querySelectorAll("[data-add]").forEach(btn=>{

      btn.addEventListener("click", ()=>{

        addToCart(shop.id, btn.getAttribute("data-add"), 1);

      });

    });

  }

  // Recent orders

  function renderRecentOrders(){

    const card=$("#recentOrdersCard"), list=$("#recentOrdersList");

    if(!card||!list) return;

    const items = state.customerHistory.slice(0,10);

    if(items.length===0){ card.hidden=true; return; }

    card.hidden=false;

    list.innerHTML = items.map(o=>`

      <div class="item">

        <div>

          <div><strong>${o.id}</strong> — ${escapeHtml(o.shopName)}</div>

          <div class="hint">${new Date(o.createdAt).toLocaleString()} • ${o.items.map(it=>`${escapeHtml(it.name)} × ${it.qty}`).join(", ")}</div>

        </div>

        <div class="actions"><div><strong>${money(o.total)}</strong></div></div>

      </div>`).join("");

  }

  // ====== CART / CHECKOUT ======

  const cartEl=$("#cart"), cartItemsEl=$("#cartItems"), cartTotalEl=$("#cartTotal");

  $("#cartClose")?.addEventListener("click",()=>{ if(cartEl) cartEl.hidden=true; });

  $("#checkoutBtn")?.addEventListener("click",()=>{

    if(cart.length===0) return toast("Cart is empty");

    const shop = state.shops.find(s=>s.id===cart[0].shopId);

    if(!shop || !shop.isOpen) return toast("Shop is closed");

    showCheckout(shop);

  });

  let cart=[];

  function addToCart(shopId, productId, qty){

    const shop = state.shops.find(s=>s.id===shopId);

    const product = shop?.products.find(p=>p.id===productId);

    if(!product) return toast("Product not found");

    if(cart.length && cart[0].shopId!==shopId) cart = [];

    const existing = cart.find(l=>l.productId===productId);

    const inCart = existing ? existing.qty : 0;

    if(product.stock <= inCart) return toast("Not enough stock");

    if(existing) existing.qty += qty; else cart.push({shopId, productId, qty});

    renderCart(); if(cartEl) cartEl.hidden=false; toast(`Added ${product.name}`);

  }

  function renderCart(){

    if(!cartItemsEl||!cartTotalEl) return;

    if(cart.length===0){ cartItemsEl.innerHTML=`<div class="hint">Your cart is empty.</div>`; cartTotalEl.textContent=money(0); return; }

    const shop = state.shops.find(s=>s.id===cart[0].shopId);

    cartItemsEl.innerHTML = cart.map(line=>{

      const p = shop?.products.find(pp=>pp.id===line.productId);

      const subtotal = (p?.price||0)*line.qty;

      return `

      <div class="item">

        <div>

          <div><strong>${escapeHtml(p?.name||"Item")}</strong></div>

          <div class="hint">${money(p?.price)} × ${line.qty}</div>

        </div>

        <div class="actions">

          <button class="icon-btn" data-dec="${line.productId}" aria-label="Decrease ${escapeHtml(p?.name||'item')}">−</button>

          <button class="icon-btn" data-inc="${line.productId}" aria-label="Increase ${escapeHtml(p?.name||'item')}">+</button>

          <button class="icon-btn" data-rm="${line.productId}" aria-label="Remove ${escapeHtml(p?.name||'item')}">Delete</button>

          <div style="min-width:80px;text-align:right"><strong>${money(subtotal)}</strong></div>

        </div>

      </div>`;

    }).join("");

    cartItemsEl.querySelectorAll("[data-dec]").forEach(b=> b.addEventListener("click",()=>{

      const pid=b.getAttribute("data-dec"); const ln=cart.find(l=>l.productId===pid); if(!ln) return;

      ln.qty=Math.max(0, ln.qty-1); if(ln.qty===0) cart=cart.filter(l=>l!==ln); renderCart();

    }));

    cartItemsEl.querySelectorAll("[data-inc]").forEach(b=> b.addEventListener("click",()=>{

      const pid=b.getAttribute("data-inc"); const ln=cart.find(l=>l.productId===pid); if(!ln) return;

      const shop = state.shops.find(s=>s.id===cart[0].shopId);

      const p = shop?.products.find(pp=>pp.id===pid);

      if(p && ln.qty>=p.stock) return toast("No more stock");

      ln.qty+=1; renderCart();

    }));

    cartItemsEl.querySelectorAll("[data-rm]").forEach(b=> b.addEventListener("click",()=>{

      const pid=b.getAttribute("data-rm"); cart=cart.filter(l=>l.productId!==pid); renderCart();

    }));

    cartTotalEl.textContent = money(getCartTotal());

  }

  function getCartTotal(){

    return cart.reduce((sum,ln)=>{

      const p = state.shops.find(s=>s.id===ln.shopId)?.products.find(pp=>pp.id===ln.productId);

      return sum+(p?.price||0)*ln.qty;

    },0);

  }

  function showCheckout(shop){

    const dlg=$("#modal"); const title=$("#modalTitle"); const body=$("#modalBody");

    if(!dlg||!title||!body) return;

    title.textContent = "Checkout";

    const cryptoEnabled = !!state.global.cryptoEnabled;

    const cryptoPct = Number(state.global.cryptoDiscountPct)||0;

    const baseTotal = getCartTotal();

    const cryptoTotal = Math.max(0, baseTotal * (1 - cryptoPct/100));

    const totalsRow = cryptoEnabled

      ? `<div class="row space" style="margin-top:6px"><div class="hint">Crypto total (${cryptoPct}% off)</div><div><strong>${money(cryptoTotal)}</strong></div></div>`

      : "";

    body.innerHTML = `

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

            <label><input type="radio" name="pay" value="cashapp" checked> Cash App ($${shop.cashTag || state.global.cashTag})</label>

            <label><input type="radio" name="pay" value="card"> Card (Shop Link)</label>

            <label><input type="radio" name="pay" value="cod"> Pay on Delivery (Cash)</label>

            <label><input type="radio" name="pay" value="square"> Square POS on Delivery</label>

            ${cryptoEnabled ? `<label><input type="radio" name="pay" value="crypto"> Crypto (${cryptoPct}% off)</label>` : ""}

          </div>

          <div id="payArea" class="item" style="margin-top:10px"></div>

        </div>

      </div>

      <div class="card">

        <div class="row space">

          <div class="row gap">

            <img src="${shop.mascot||BRAND_ASSETS.mascotUrl||FALLBACKS.product}" style="width:40px;height:40px;border-radius:50%;object-fit:cover" alt="">

            <div class="hint">Shop: <strong>${escapeHtml(shop.name)}</strong></div>

          </div>

          <div>

            <div class="row space"><div><strong>Total:</strong></div><div><strong id="totalBase">${money(baseTotal)}</strong></div></div>

            ${totalsRow}

          </div>

        </div>

      </div>

      <div class="row gap" style="margin-top:10px; justify-content:flex-end">

        <button id="btnPlaceOrder" class="btn primary">Place Order</button>

      </div>

    `;

    const payArea = body.querySelector("#payArea");

    function renderPay(){

      const method = body.querySelector('input[name="pay"]:checked')?.value;

      const total = (method==="crypto" && cryptoEnabled) ? cryptoTotal : baseTotal;

      if(method==="cashapp"){

        const tag = shop.cashTag || state.global.cashTag;

        const note = encodeURIComponent(`Order ${new Date().toISOString().slice(0,10)}`);

        const cashUrl = `https://cash.app/$${encodeURIComponent(tag)}?amount=${encodeURIComponent(total.toFixed(2))}&note=${note}`;

        const useProvidedQR = BRAND_ASSETS.cashAppQrUrl && BRAND_ASSETS.cashAppQrUrl.length>0;

        const qr = useProvidedQR

          ? `<img src="${BRAND_ASSETS.cashAppQrUrl}" alt="Cash App QR" style="width:220px;height:220px;object-fit:contain;border-radius:12px;background:#fff"/>`

          : `<img src="https://api.qrserver.com/v1/create-qr-code/?size=220x220&data=${encodeURIComponent(cashUrl)}" alt="Cash App QR" />`;

        payArea.innerHTML = `

          <div>

            <div class="hint">Scan to pay via Cash App ($${tag}) or tap to open:</div>

            <a href="${cashUrl}" target="_blank" class="btn light" style="margin:6px 0">Open Cash App</a>

            <div style="margin-top:8px">${qr}</div>

          </div>`;

      } else if(method==="card"){

        if(shop.paymentLink || state.global.cardLink){

          const url = shop.paymentLink || state.global.cardLink;

          payArea.innerHTML = `<div><div class="hint">Pay securely with our processor:</div><a href="${url}" target="_blank" class="btn light">Open Payment Link</a></div>`;

        } else {

          payArea.innerHTML = `<div class="hint">No card link set. Choose Cash App, COD, or Square POS.</div>`;

        }

      } else if(method==="square"){

        payArea.innerHTML = `<div class="hint">Card will be charged on delivery via Square reader.</div>`;

      } else if(method==="crypto" && cryptoEnabled){

        const demoAddr="bc1q-demo-addr-happy-hippie";

        const data = `crypto:BTC?address=${demoAddr}&amount=${total.toFixed(2)}`;

        payArea.innerHTML = `

          <div>

            <div class="hint">Scan to pay with crypto (demo QR):</div>

            <img src="https://api.qrserver.com/v1/create-qr-code/?size=220x220&data=${encodeURIComponent(data)}" alt="Crypto QR"/>

            <div class="hint" style="margin-top:8px">Amount: ${money(total)} (after ${cryptoPct}% discount)</div>

          </div>`;

      } else {

        payArea.innerHTML = `<div class="hint">You will pay at delivery. Please have your ID ready.</div>`;

      }

    }

    renderPay();

    body.querySelectorAll('input[name="pay"]').forEach(r=>r.addEventListener('change', renderPay));

    body.querySelector("#btnPlaceOrder")?.addEventListener("click", ()=>{

      const name = body.querySelector("#cusName")?.value.trim();

      const phone = body.querySelector("#cusPhone")?.value.trim();

      const address = body.querySelector("#cusAddress")?.value.trim();

      const is21 = body.querySelector("#age21")?.checked;

      const method = body.querySelector('input[name="pay"]:checked')?.value || "cod";

      if(!name || !phone || !address) return toast("Fill name, phone, address");

      if(!is21) return toast("Confirm 21+ to proceed");

      // stock check

      for(const line of cart){

        const p = state.shops.find(s=>s.id===line.shopId)?.products.find(pp=>pp.id===line.productId);

        if(!p || p.stock < line.qty) return toast("Stock changed, adjust cart");

      }

      // decrement

      cart.forEach(line=>{

        const p = state.shops.find(s=>s.id===line.shopId)?.products.find(pp=>pp.id===line.productId);

        if(p) p.stock -= line.qty;

      });

      const itemsReadable = cart.map(l=>{

        const p = state.shops.find(s=>s.id===l.shopId)?.products.find(pp=>pp.id===l.productId);

        return { productId:l.productId, qty:l.qty, name:p?.name||"Item", price:p?.price||0 };

      });

      const shop2 = state.shops.find(s=>s.id===cart[0].shopId);

      const baseTotal = getCartTotal();

      const cryptoTotal = Math.max(0, baseTotal * (1 - (Number(state.global.cryptoDiscountPct)||0)/100));

      const totalFinal = (method==="crypto" && state.global.cryptoEnabled) ? cryptoTotal : baseTotal;

      const order = {

        id: "ORD-" + Math.random().toString(36).slice(2,7).toUpperCase(),

        shopId: shop2?.id,

        items: itemsReadable.map(x=>({ productId:x.productId, qty:x.qty })),

        total: totalFinal,

        status: "placed",

        paymentMethod: method,

        customer: { name, phone, address },

        createdAt: new Date().toISOString(),

        driverId: null

      };

      state.orders.unshift(order);

      state.customerHistory.unshift({

        id: order.id, createdAt: order.createdAt, total: order.total,

        shopName: shop2?.name || "Shop", items: itemsReadable

      });

      state.customerHistory = state.customerHistory.slice(0,10);

      save();

      cart=[]; renderCart(); renderCustomer(); renderRecentOrders();

      $("#modal")?.close();

      toast(`Order ${order.id} placed!`);

    });

    dlg.showModal();

  }

  // ====== SHOP OWNER ======

  const ownerShopSelect=$("#ownerShopSelect"); const ownerPin=$("#ownerPin");

  let currentOwnerShopId=null;

  function renderShopLogin(){

    if(ownerShopSelect){

      ownerShopSelect.innerHTML = state.shops.map(s=>`<option value="${s.id}">${escapeHtml(s.name)}</option>`).join("");

    }

    $("#shopLogin").hidden=false;

    $("#shopDashboard").hidden=true;

  }

  $("#ownerLoginBtn")?.addEventListener("click", ownerLogin);

  $("#btnOwnerLogout")?.addEventListener("click", ownerLogout);

  $("#btnOwnerSettings")?.addEventListener("click", openOwnerSettings);

  $("#btnSeedDemo")?.addEventListener("click", ()=> seedOrClear(true));

  $("#btnClearDemo")?.addEventListener("click", ()=> seedOrClear(false));

  function ownerLogin(){

    const shopId = ownerShopSelect?.value;

    const pin = ownerPin?.value.trim();

    const shop = state.shops.find(s=>s.id===shopId);

    if(!shop) return toast("Select a shop");

    if(pin !== shop.ownerPin) return toast("Wrong PIN");

    currentOwnerShopId = shopId; if(ownerPin) ownerPin.value="";

    $("#shopLogin").hidden=true; $("#shopDashboard").hidden=false;

    $("#shopDashTitle").textContent = `${shop.name} — Dashboard`;

    $("#ownerShopLogo").src = shop.logo || BRAND_ASSETS.logoUrl || FALLBACKS.product;

    renderOwnerProducts(); renderOwnerOrders();

  }

  function ownerLogout(){ currentOwnerShopId=null; $("#shopLogin").hidden=false; $("#shopDashboard").hidden=true; }

  function seedOrClear(add=true){

    const shop = state.shops.find(s=>s.id===currentOwnerShopId); if(!shop) return;

    if(add){

      const fresh = seedProducts.map(p=>({ ...p, id:uid() }));

      shop.products = fresh;

      toast("Demo inventory added");

    } else {

      shop.products = [];

      toast("Products cleared");

    }

    save(); renderOwnerProducts(); renderCustomer();

  }

  function renderOwnerProducts(){

    const shop = state.shops.find(s=>s.id===currentOwnerShopId);

    const wrap = $("#ownerProducts"); if(!wrap||!shop){ if(wrap) wrap.innerHTML=""; return; }

    if((shop.products||[]).length===0){

      wrap.innerHTML = `<div class="card"><div class="hint">No products yet. Click “+ Product”.</div></div>`; return;

    }

    wrap.innerHTML = shop.products.map(p=>`

      <div class="product">

        <img loading="lazy" src="${resolveImg(p.image)}" alt="${escapeHtml(p.name)}">

        <div class="title">${escapeHtml(p.name)}</div>

        <div class="meta"><span>${escapeHtml(p.category||'')}</span><strong>${money(p.price)}</strong></div>

        <div class="row gap">

          <span class="badge ${p.active?'':'warn'}">${p.active?'Active':'Hidden'}</span>

          <span class="badge ${p.stock>0?'':'warn'}">${p.stock>0?('Stock '+p.stock):'Out'}</span>

        </div>

        <div class="row gap" style="margin-top:6px">

          <button class="btn small light" data-edit="${p.id}">Edit</button>

          <button class="btn small danger" data-del="${p.id}">Delete</button>

        </div>

      </div>`).join("");

    wrap.querySelectorAll("[data-edit]").forEach(b=> b.addEventListener("click",()=> editProduct(b.getAttribute("data-edit"))));

    wrap.querySelectorAll("[data-del]").forEach(b=> b.addEventListener("click",()=>{

      const pid=b.getAttribute("data-del"); shop.products = shop.products.filter(p=>p.id!==pid);

      save(); renderOwnerProducts(); toast("Deleted");

    }));

  }

  $("#btnAddProduct")?.addEventListener("click", ()=> editProduct(null));

  function editProduct(productId){

    const shop = state.shops.find(s=>s.id===currentOwnerShopId); if(!shop) return;

    const p = shop.products.find(pp=>pp.id===productId) || { id:uid(), name:"", price:0, image:"", category:"", stock:0, active:true };

    openModal(p?.name?"Edit Product":"New Product", el=>{

      el.innerHTML = `

        <div class="grid slim">

          <div class="card">

            <div class="row gap wrap">

              <input id="pName" placeholder="Name" value="${escapeHtml(p.name)}"/>

              <input id="pPrice" type="number" step="0.01" min="0" placeholder="Price" value="${p.price}"/>

              <input id="pCategory" placeholder="Category" value="${escapeHtml(p.category||'')}"/>

              <input id="pStock" type="number" min="0" placeholder="Stock" value="${p.stock}"/>

            </div>

            <input id="pImage" placeholder="Image URL" value="${escapeHtml(p.image||'')}" style="margin-top:8px"/>

            <div class="row gap" style="margin-top:8px"><label><input id="pActive" type="checkbox" ${p.active?'checked':''}/> Active</label></div>

          </div>

          <div class="card">

            <h3>Preview</h3>

            <div class="product">

              <img id="previewImg" src="${resolveImg(p.image)}" alt="">

              <div class="title" id="previewName">${escapeHtml(p.name)||'Name'}</div>

              <div class="meta"><span id="previewCat">${escapeHtml(p.category||'')}</span><strong id="previewPrice">${money(p.price||0)}</strong></div>

            </div>

          </div>

        </div>

        <div class="row gap" style="justify-content:flex-end;margin-top:10px"><button id="btnSaveProduct" class="btn primary">Save</button></div>

      `;

      const iName=el.querySelector("#pName"), iPrice=el.querySelector("#pPrice"), iCat=el.querySelector("#pCategory"), iImg=el.querySelector("#pImage");

      [iName,iPrice,iCat,iImg].forEach(inp=> inp.addEventListener("input", ()=>{

        el.querySelector("#previewName").textContent = iName.value || "Name";

        el.querySelector("#previewPrice").textContent = money(parseFloat(iPrice.value||"0"));

        el.querySelector("#previewCat").textContent = iCat.value || "";

        el.querySelector("#previewImg").src = resolveImg(iImg.value);

      }));

      el.querySelector("#btnSaveProduct")?.addEventListener("click",()=>{

        const data={

          id:p.id||uid(),

          name:iName.value.trim(),

          price:Math.max(0, parseFloat(iPrice.value||"0")),

          category:iCat.value.trim(),

          image:resolveImg(iImg.value),

          stock:Math.max(0, parseInt(el.querySelector("#pStock").value||"0",10)),

          active:el.querySelector("#pActive").checked

        };

        if(!data.name) return toast("Name required");

        const existing = shop.products.find(x=>x.id===data.id);

        if(existing) Object.assign(existing,data); else shop.products.unshift(data);

        save(); closeModal(); renderOwnerProducts(); toast("Saved");

      });

    });

  }

  function openOwnerSettings(){

    const shop = state.shops.find(s=>s.id===currentOwnerShopId); if(!shop) return;

    openModal("Shop Settings", el=>{

      el.innerHTML = `

        <div class="grid slim">

          <div class="card">

            <div class="row gap wrap">

              <input id="sName" placeholder="Shop Name" value="${escapeHtml(shop.name)}"/>

              <input id="sLogo" placeholder="Logo URL" value="${escapeHtml(shop.logo||'')}"/>

              <input id="sMasc" placeholder="Mascot URL" value="${escapeHtml(shop.mascot||'')}"/>

              <input id="sPin" placeholder="Owner PIN" value="${escapeHtml(shop.ownerPin||'')}"/>

            </div>

            <div class="row gap wrap" style="margin-top:8px">

              <input id="sCash" placeholder="CashTag (no $)" value="${escapeHtml(shop.cashTag||state.global.cashTag)}"/>

              <input id="sCard" placeholder="Card Link (Stripe/Square/etc)" value="${escapeHtml(shop.paymentLink||'')}"/>

              <label><input id="sOpen" type="checkbox" ${shop.isOpen?'checked':''}/> Open for orders</label>

            </div>

          </div>

        </div>

        <div class="row gap" style="justify-content:flex-end;margin-top:10px"><button id="sSave" class="btn primary">Save</button></div>

      `;

      el.querySelector("#sSave")?.addEventListener("click", ()=>{

        shop.name = el.querySelector("#sName").value.trim() || shop.name;

        shop.logo = el.querySelector("#sLogo").value.trim() || shop.logo;

        shop.mascot = el.querySelector("#sMasc").value.trim() || shop.mascot;

        shop.ownerPin = el.querySelector("#sPin").value.trim() || shop.ownerPin;

        shop.cashTag = el.querySelector("#sCash").value.trim() || shop.cashTag;

        shop.paymentLink = el.querySelector("#sCard").value.trim() || shop.paymentLink;

        shop.isOpen = !!el.querySelector("#sOpen").checked;

        save(); closeModal(); ownerLogin(); renderCustomer(); toast("Settings saved");

      });

    });

  }

  function renderOwnerOrders(){

    const shop = state.shops.find(s=>s.id===currentOwnerShopId);

    const wrap=$("#ownerOrders"); if(!wrap||!shop) return;

    const list = state.orders.filter(o=>o.shopId===shop.id);

    if(list.length===0){ wrap.innerHTML=`<div class="hint">No orders yet.</div>`; return; }

    wrap.innerHTML = list.map(o=>{

      return `

        <div class="item">

          <div>

            <div><strong>${o.id}</strong> — <span class="badge">${o.status}</span></div>

            <div class="hint">${escapeHtml(o.customer.name)} • ${escapeHtml(o.customer.phone)} • ${escapeHtml(o.customer.address)}</div>

            <div class="hint">Payment: ${escapeHtml(o.paymentMethod.toUpperCase())} • ${new Date(o.createdAt).toLocaleString()}</div>

            <div class="hint">Items: ${o.items.map(it=>{

              const p = shop.products.find(pp=>pp.id===it.productId);

              return `${escapeHtml(p?.name||'Item')} × ${it.qty}`;

            }).join(", ")}</div>

          </div>

          <div class="actions">

            ${statusButtons(o.status).map(s=>`<button class="btn small light" data-status="${o.id}:${s}">${labelStatus(s)}</button>`).join("")}

          </div>

        </div>`;

    }).join("");

    wrap.querySelectorAll("[data-status]").forEach(b=> b.addEventListener("click",()=>{

      const [oid,next]=(b.getAttribute("data-status")||"").split(":");

      const order=state.orders.find(x=>x.id===oid);

      if(order){ order.status=next; save(); renderOwnerOrders(); toast(`Order ${oid} → ${next}`); }

    }));

  }

  function statusButtons(current){ const flow=["placed","accepted","out_for_delivery","delivered"]; const idx=flow.indexOf(current); if(idx===-1) return []; if(idx<flow.length-1) return [flow[idx+1]]; return []; }

  function labelStatus(s){ return ({placed:"Accept",accepted:"Send Out",out_for_delivery:"Delivered",delivered:"Delivered"})[s] || s; }

  // ====== DRIVER ======

  let currentDriverId=null;

  function renderDriverLogin(){

    $("#driverLogin").hidden=false;

    $("#driverDash").hidden=true;

  }

  $("#driverLoginBtn")?.addEventListener("click", ()=>{

    const name=$("#driverName")?.value.trim();

    const pin=$("#driverPin")?.value.trim();

    if(!name||!pin) return toast("Enter name & PIN");

    const drv = state.drivers.find(d=>d.name.toLowerCase()===name.toLowerCase() && d.pin===pin && d.active);

    if(!drv) return toast("Driver not found or wrong PIN");

    currentDriverId = drv.id;

    $("#driverName").value=""; $("#driverPin").value="";

    $("#driverLogin").hidden=true; $("#driverDash").hidden=false;

    $("#driverDashTitle").textContent = `Driver — ${drv.name}`;

    renderDriverOrders();

  });

  $("#btnDriverLogout")?.addEventListener("click", ()=>{

    currentDriverId=null; $("#driverLogin").hidden=false; $("#driverDash").hidden=true;

  });

  function renderDriverOrders(){

    const wrap=$("#driverOrders"); if(!wrap) return;

    const mine = state.orders.filter(o=>["accepted","out_for_delivery","placed"].includes(o.status));

    if(mine.length===0){ wrap.innerHTML=`<div class="hint">No orders right now.</div>`; return; }

    wrap.innerHTML = mine.map(o=>{

      const shop = state.shops.find(s=>s.id===o.shopId);

      const assigned = o.driverId ? (state.drivers.find(d=>d.id===o.driverId)?.name || "Driver") : "Unassigned";

      const canClaim = !o.driverId;

      const isMine = o.driverId === currentDriverId;

      return `

        <div class="item">

          <div>

            <div><strong>${o.id}</strong> — ${escapeHtml(shop?.name||'Shop')}</div>

            <div class="hint">${escapeHtml(o.customer.name)} • ${escapeHtml(o.customer.phone)} • ${escapeHtml(o.customer.address)}</div>

            <div class="hint">Status: ${escapeHtml(o.status)} • Driver: ${escapeHtml(assigned)}</div>

            <div class="hint">Total: ${money(o.total)}</div>

          </div>

          <div class="actions">

            ${canClaim ? `<button class="btn small" data-claim="${o.id}">Claim</button>` : ""}

            ${isMine && o.status==="accepted" ? `<button class="btn small" data-go="${o.id}">Start Delivery</button>` : ""}

            ${isMine && o.status==="out_for_delivery" ? `<button class="btn small" data-done="${o.id}">Delivered</button>` : ""}

          </div>

        </div>`;

    }).join("");

    wrap.querySelectorAll("[data-claim]").forEach(b=> b.addEventListener("click",()=>{

      const o = state.orders.find(x=>x.id===b.getAttribute("data-claim")); if(!o) return;

      o.driverId = currentDriverId; if(o.status==="placed") o.status="accepted";

      save(); renderDriverOrders(); toast(`Claimed ${o.id}`);

    }));

    wrap.querySelectorAll("[data-go]").forEach(b=> b.addEventListener("click",()=>{

      const o = state.orders.find(x=>x.id===b.getAttribute("data-go")); if(!o) return;

      o.status="out_for_delivery"; save(); renderDriverOrders(); toast(`On the way: ${o.id}`);

    }));

    wrap.querySelectorAll("[data-done]").forEach(b=> b.addEventListener("click",()=>{

      const o = state.orders.find(x=>x.id===b.getAttribute("data-done")); if(!o) return;

      o.status="delivered"; save(); renderDriverOrders(); toast(`Delivered: ${o.id}`);

    }));

  }

  // ====== ADMIN ======

  function renderAdminLogin(){

    $("#adminLogin").hidden=false;

    $("#adminDash").hidden=true;

  }

  $("#adminLoginBtn")?.addEventListener("click", ()=>{

    if($("#adminPin")?.value.trim() !== CONFIG.adminPin) return toast("Wrong admin PIN");

    $("#adminPin").value="";

    $("#adminLogin").hidden=true; $("#adminDash").hidden=false;

    renderAdmin();

  });

  $("#btnAdminLogout")?.addEventListener("click", ()=>{

    $("#adminLogin").hidden=false; $("#adminDash").hidden=true;

  });

  $("#btnNewShop")?.addEventListener("click", ()=>{

    openModal("New Shop", el=>{

      el.innerHTML = `

        <div class="row gap wrap">

          <input id="nName" placeholder="Shop Name"/>

          <input id="nLogo" placeholder="Logo URL (optional)"/>

          <input id="nMasc" placeholder="Mascot URL (optional)"/>

          <input id="nPin" placeholder="Owner PIN"/>

        </div>

        <div class="row gap" style="margin-top:10px; justify-content:flex-end">

          <button id="nCreate" class="btn">Create</button>

        </div>`;

      el.querySelector("#nCreate")?.addEventListener("click", ()=>{

        const name = el.querySelector("#nName").value.trim();

        const logo = el.querySelector("#nLogo").value.trim() || BRAND_ASSETS.logoUrl || FALLBACKS.product;

        const masc = el.querySelector("#nMasc").value.trim() || BRAND_ASSETS.mascotUrl || FALLBACKS.product;

        const pin = el.querySelector("#nPin").value.trim() || "0000";

        if(!name) return toast("Name required");

        state.shops.push({ id:uid(), name, isOpen:true, logo, mascot:masc, cashTag:state.global.cashTag, paymentLink:state.global.cardLink, ownerPin:pin, products:[] });

        save(); closeModal(); renderAdmin(); renderCustomer(); toast("Shop created");

      });

    });

  });

  $("#btnExport")?.addEventListener("click", ()=>{ $("#backupArea").value = JSON.stringify(state, null, 2); toast("Data exported below"); });

  $("#btnImport")?.addEventListener("click", ()=>{

    try{

      const txt=$("#backupArea").value; if(!txt) return toast("Paste JSON first");

      state = JSON.parse(txt); save(); renderAdmin(); renderCustomer(); toast("Imported");

    } catch{ toast("Invalid JSON"); }

  });

  $("#gsSave")?.addEventListener("click", ()=>{

    state.global.cashTag = $("#gsCashTag").value.trim() || state.global.cashTag;

    state.global.cardLink = $("#gsCardLink").value.trim() || state.global.cardLink;

    state.global.cryptoEnabled = ($("#gsCrypto").value === "on");

    state.global.cryptoDiscountPct = Math.max(0, Math.min(50, parseInt($("#gsCryptoPct").value||state.global.cryptoDiscountPct, 10)));

    save(); syncCryptoChip(); toast("Global settings saved");

  });

  $("#gSave")?.addEventListener("click", ()=>{

    state.global.guides = {

      owner: $("#gOwner").value.trim() || "",

      customer: $("#gCustomer").value.trim() || "",

      driver: $("#gDriver").value.trim() || "",

      payments: $("#gPayments").value.trim() || "",

      crypto: $("#gCrypto").value.trim() || ""

    };

    save(); toast("Guide links saved"); renderHelp();

  });

  function renderAdmin(){

    const shopsEl=$("#adminShops"), ordersEl=$("#adminOrders"), driversEl=$("#adminDrivers");

    if(shopsEl){

      shopsEl.innerHTML = state.shops.map(s=>`

        <div class="item">

          <div class="row gap">

            <img src="${s.logo || BRAND_ASSETS.logoUrl || FALLBACKS.product}" class="shop-logo" alt="">

            <div>

              <div><strong>${escapeHtml(s.name)}</strong> — <span class="badge ${s.isOpen?'':'warn'}">${s.isOpen?'Open':'Closed'}</span></div>

              <div class="hint">CashTag: $${escapeHtml(s.cashTag || '—')} • Card Link: ${s.paymentLink ? '✓' : '—'}</div>

            </div>

          </div>

          <div class="actions">

            <button class="btn small light" data-impersonate="${s.id}">Impersonate Owner</button>

            <button class="btn small light" data-toggle="${s.id}">${s.isOpen?'Close':'Open'}</button>

            <button class="btn small danger" data-delshop="${s.id}">Delete</button>

          </div>

        </div>`).join("");

      shopsEl.querySelectorAll("[data-toggle]").forEach(b=> b.addEventListener("click",()=>{

        const s=state.shops.find(x=>x.id===b.getAttribute("data-toggle")); if(!s) return;

        s.isOpen=!s.isOpen; save(); renderAdmin(); renderCustomer();

      }));

      shopsEl.querySelectorAll("[data-delshop]").forEach(b=> b.addEventListener("click",()=>{

        const idd=b.getAttribute("data-delshop");

        if(!confirm("Delete this shop?")) return;

        state.shops=state.shops.filter(x=>x.id!==idd);

        state.orders=state.orders.filter(o=>o.shopId!==idd);

        save(); renderAdmin(); renderCustomer();

      }));

      shopsEl.querySelectorAll("[data-impersonate]").forEach(b=> b.addEventListener("click",()=>{

        currentOwnerShopId = b.getAttribute("data-impersonate");

        document.querySelector(".tab[data-view='shop']")?.click();

        $("#shopLogin").hidden=true; $("#shopDashboard").hidden=false;

        const sh=state.shops.find(s=>s.id===currentOwnerShopId);

        $("#shopDashTitle").textContent = `${sh?.name||'Shop'} — Dashboard (Impersonated)`;

        $("#ownerShopLogo").src = sh?.logo || BRAND_ASSETS.logoUrl || FALLBACKS.product;

        renderOwnerProducts(); renderOwnerOrders(); toast("Impersonating owner");

      }));

    }

    if(ordersEl){

      ordersEl.innerHTML = (state.orders.length? state.orders.map(o=>{

        const shop = state.shops.find(s=>s.id===o.shopId);

        return `

          <div class="item">

            <div>

              <div><strong>${o.id}</strong> — ${escapeHtml(shop?.name||'Shop')} — <span class="badge">${o.status}</span></div>

              <div class="hint">${escapeHtml(o.customer.name)} • ${escapeHtml(o.customer.phone)} • ${escapeHtml(o.customer.address)}</div>

              <div class="hint">Payment: ${escapeHtml(o.paymentMethod)} • ${new Date(o.createdAt).toLocaleString()} • Total: ${money(o.total)}</div>

            </div>

            <div class="actions">

              <button class="btn small light" data-cancel="${o.id}">Cancel</button>

            </div>

          </div>`;

      }).join("") : `<div class="hint">No orders yet.</div>`);

      ordersEl.querySelectorAll("[data-cancel]").forEach(b=> b.addEventListener("click",()=>{

        const o=state.orders.find(x=>x.id===b.getAttribute("data-cancel"));

        if(o){ o.status="canceled"; save(); renderAdmin(); toast(`Canceled ${o.id}`); }

      }));

    }

    if(driversEl){

      driversEl.innerHTML = state.drivers.map(d=>`

        <div class="item">

          <div>

            <div><strong>${escapeHtml(d.name)}</strong> — <span class="badge ${d.active?'':'warn'}">${d.active?'Active':'Inactive'}</span></div>

            <div class="hint">PIN: ${escapeHtml(d.pin)}</div>

          </div>

          <div class="actions">

            <button class="btn small light" data-toggle-driver="${d.id}">${d.active?'Deactivate':'Activate'}</button>

            <button class="btn small" data-edit-driver="${d.id}">Edit</button>

            <button class="btn small danger" data-del-driver="${d.id}">Delete</button>

          </div>

        </div>`).join("") + `

        <div class="row gap" style="margin-top:8px">

          <input id="newDrvName" placeholder="Driver Name"/>

          <input id="newDrvPin" placeholder="Driver PIN"/>

          <button id="addDriver" class="btn">Add Driver</button>

        </div>`;

      $("#addDriver")?.addEventListener("click",()=>{

        const name=$("#newDrvName")?.value.trim(), pin=$("#newDrvPin")?.value.trim();

        if(!name||!pin) return toast("Enter name & PIN");

        state.drivers.push({ id:uid(), name, pin, active:true }); save(); renderAdmin(); toast("Driver added");

      });

      driversEl.querySelectorAll("[data-toggle-driver]").forEach(b=> b.addEventListener("click",()=>{

        const d=state.drivers.find(x=>x.id===b.getAttribute("data-toggle-driver")); if(!d) return;

        d.active=!d.active; save(); renderAdmin();

      }));

      driversEl.querySelectorAll("[data-edit-driver]").forEach(b=> b.addEventListener("click",()=>{

        const d=state.drivers.find(x=>x.id===b.getAttribute("data-edit-driver")); if(!d) return;

        openModal("Edit Driver", el=>{

          el.innerHTML = `

            <div class="row gap wrap">

              <input id="drvName" value="${escapeHtml(d.name)}"/>

              <input id="drvPin" value="${escapeHtml(d.pin)}"/>

            </div>

            <div class="row gap" style="justify-content:flex-end;margin-top:10px"><button id="saveDrv" class="btn">Save</button></div>`;

          el.querySelector("#saveDrv")?.addEventListener("click",()=>{

            d.name = el.querySelector("#drvName").value.trim() || d.name;

            d.pin  = el.querySelector("#drvPin").value.trim() || d.pin;

            save(); closeModal(); renderAdmin(); toast("Saved");

          });

        });

      }));

      driversEl.querySelectorAll("[data-del-driver]").forEach(b=> b.addEventListener("click",()=>{

        const idd = b.getAttribute("data-del-driver");

        state.drivers = state.drivers.filter(x=>x.id!==idd);

        state.orders.forEach(o=>{ if(o.driverId===idd) o.driverId=null; });

        save(); renderAdmin();

      }));

    }

    // load globals into inputs

    $("#gsCashTag") && ($("#gsCashTag").value = state.global.cashTag||"");

    $("#gsCardLink") && ($("#gsCardLink").value = state.global.cardLink||"");

    $("#gsCrypto") && ($("#gsCrypto").value = state.global.cryptoEnabled?"on":"off");

    $("#gsCryptoPct") && ($("#gsCryptoPct").value = state.global.cryptoDiscountPct||10);

    // load guides

    $("#gOwner") && ($("#gOwner").value = state.global.guides.owner||"");

    $("#gCustomer") && ($("#gCustomer").value = state.global.guides.customer||"");

    $("#gDriver") && ($("#gDriver").value = state.global.guides.driver||"");

    $("#gPayments") && ($("#gPayments").value = state.global.guides.payments||"");

    $("#gCrypto") && ($("#gCrypto").value = state.global.guides.crypto||"");

  }

  // ====== HELP / GUIDES ======

  function renderHelp(){

    const UL = $("#guidesList"); if(!UL) return;

    const G = state.global.guides || {};

    const items = [

      ["Shop Owner Guide", G.owner],

      ["Customer Guide",  G.customer],

      ["Driver Guide",    G.driver],

      ["Payments Guide",  G.payments],

      ["Crypto Payments Flyer", G.crypto],

    ].filter(([_,url])=>url && url.length>0);

    if(items.length===0){ UL.innerHTML = `<li class="hint">Admin: add guide URLs in Admin → Guides.</li>`; return; }

    UL.innerHTML = items.map(([name,url])=>`<li><a href="${url}" target="_blank" class="btn light">${escapeHtml(name)}</a></li>`).join("");

  }

  // ====== MODAL HELPERS ======

  function openModal(title, render){

    const dlg=$("#modal"), mTitle=$("#modalTitle"), mBody=$("#modalBody");

    if(!dlg||!mTitle||!mBody) return;

    mTitle.textContent=title; mBody.innerHTML="";

    dlg.showModal(); render?.(mBody);

  }

  function closeModal(){ $("#modal")?.close(); }

  // ====== START ======

  // seed skeletons

  buildSkeleton();

  // default view + render

  showView("customer");

  renderCart();

  renderRecentOrders();

});