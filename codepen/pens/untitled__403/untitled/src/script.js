// Happy Hippie Deliveries — Frontend App (LocalStorage)
// Paste this in CodePen's JS pane.
// Change CONFIG below to your business settings.

document.addEventListener('DOMContentLoaded', () => {
  /********************
   * CONFIG
   ********************/
  const CONFIG = {
    businessName: "Happy Hippie Deliveries",
    tagline: "what you want, when you want it — fast • reliable • discreet",
    adminPin: "HHD-ADMIN-420",       // CHANGE THIS ASAP
    currency: "USD",
    cashTagFallback: "yourCashTag",   // Used if a shop hasn't set a CashTag in settings
    promo: "🔥 First-time customers: use code HIPPY10 at checkout (manual).",
  };

  /********************
   * STATE & STORAGE
   ********************/
  const LS_KEY = "happyHippieState_v1";

  const defaultState = () => ({
    shops: [
      {
        id: id(),
        name: "Mellow Meadow Headshop",
        isOpen: true,
        logo: "https://images.unsplash.com/photo-1523961131990-5ea7c61b2107?q=80&w=1200&auto=format&fit=crop",
        cashTag: "MellowMeadow", // Cash App $cashtag (without $)
        paymentLink: "",         // e.g., Stripe Payment Link URL
        ownerPin: "1234",
        products: [
          { id: id(), name: "Classic Glass Pipe", price: 19.99, image: "https://images.unsplash.com/photo-1600959907703-125ba1374a12?q=80&w=1200&auto=format&fit=crop", category: "Glass", stock: 12, active: true },
          { id: id(), name: "Herbal Grinder", price: 24.00, image: "https://images.unsplash.com/photo-1613478223719-2c4c7e7d31e9?q=80&w=1200&auto=format&fit=crop", category: "Tools", stock: 25, active: true },
          { id: id(), name: "Rolling Papers (1¼)", price: 3.50, image: "https://images.unsplash.com/photo-1542601906990-b4d3fb778b09?q=80&w=1200&auto=format&fit=crop", category: "Papers", stock: 100, active: true },
        ]
      },
      {
        id: id(),
        name: "Groovy Garden Smoke Co.",
        isOpen: true,
        logo: "https://images.unsplash.com/photo-1506377247377-2a5b3b417ebb?q=80&w=1200&auto=format&fit=crop",
        cashTag: "GroovyGarden",
        paymentLink: "",
        ownerPin: "5678",
        products: [
          { id: id(), name: "Vape Battery USB-C", price: 29.99, image: "https://images.unsplash.com/photo-1512149177596-f817c7ef5d43?q=80&w=1200&auto=format&fit=crop", category: "Vape", stock: 18, active: true },
          { id: id(), name: "Silicone Ashtray", price: 8.99, image: "https://images.unsplash.com/photo-1620641788421-7b4d9df610cf?q=80&w=1200&auto=format&fit=crop", category: "Accessories", stock: 35, active: true },
          { id: id(), name: "Smell-Proof Pouch", price: 14.50, image: "https://images.unsplash.com/photo-1572374387331-0c24bd7c903c?q=80&w=1200&auto=format&fit=crop", category: "Storage", stock: 20, active: true },
        ]
      }
    ],
    orders: [],
    drivers: [
      { id: id(), name: "Ace", pin: "4242", active: true }
    ]
  });

  let state = load();

  function load() {
    const raw = localStorage.getItem(LS_KEY);
    if (!raw) {
      const s = defaultState();
      localStorage.setItem(LS_KEY, JSON.stringify(s));
      return s;
    }
    try { return JSON.parse(raw); } catch {
      const s = defaultState();
      localStorage.setItem(LS_KEY, JSON.stringify(s));
      return s;
    }
  }
  function save() { localStorage.setItem(LS_KEY, JSON.stringify(state)); }
  function id() { return Math.random().toString(36).slice(2) + Date.now().toString(36); }
  const $ = sel => document.querySelector(sel);
  const $$ = sel => Array.from(document.querySelectorAll(sel));
  function money(n){ return new Intl.NumberFormat("en-US", {style:"currency", currency: CONFIG.currency}).format(n || 0); }
  function toast(msg, ms=2200){ const t=$("#toast"); t.textContent=msg; t.hidden=false; setTimeout(()=>t.hidden=true, ms); }

  /********************
   * INITIALIZE UI
   ********************/
  $("#appTitle").textContent = CONFIG.businessName;
  $("#appTagline").textContent = CONFIG.tagline;

  // Tabs
  $$(".tab").forEach(btn=>{
    btn.addEventListener("click", ()=>{
      $$(".tab").forEach(b=>b.classList.remove("active"));
      btn.classList.add("active");
      const target = btn.dataset.view;
      showView(target);
    });
  });

  function showView(view){
    $$(".view").forEach(v=>v.hidden=true);
    $("#view-"+view).hidden=false;
    if(view==="customer") renderCustomer();
    if(view==="shop") renderShopLogin();
    if(view==="driver") renderDriverLogin();
    if(view==="admin") {/* no-op */ }
  }

  /********************
   * CUSTOMER FLOW
   ********************/
  const customerShopSelect = $("#customerShopSelect");
  const productGrid = $("#productGrid");
  const promoStrip = $("#promoStrip");
  const shopOpenBadge = $("#shopOpenBadge");

  function renderCustomer(){
    // Shops in select
    customerShopSelect.innerHTML = state.shops.map(s => `<option value="${s.id}">${s.name}</option>`).join("");
    if (!customerShopSelect.value && state.shops[0]) customerShopSelect.value = state.shops[0].id;
    const shop = getCurrentCustomerShop();
    // Badge
    shopOpenBadge.textContent = shop.isOpen ? "Open" : "Closed";
    shopOpenBadge.className = "badge " + (shop.isOpen ? "" : "warn");

    // Promo
    if(CONFIG.promo) { promoStrip.textContent = CONFIG.promo; promoStrip.hidden=false; } else { promoStrip.hidden=true; }

    // Products
    renderProductGrid(shop);

    // Bind change
    customerShopSelect.onchange = () => renderCustomer();
  }

  function getCurrentCustomerShop(){ return state.shops.find(s => s.id === customerShopSelect.value) || state.shops[0]; }

  function renderProductGrid(shop){
    const active = shop.products.filter(p=>p.active);
    if(active.length===0){
      productGrid.innerHTML = `<div class="card"><strong>No active products yet.</strong></div>`;
      return;
    }
    productGrid.innerHTML = active.map(p => `
      <div class="product">
        <img src="${p.image || ''}" alt="">
        <div class="title">${p.name}</div>
        <div class="meta">
          <span>${p.category || ''}</span>
          <strong>${money(p.price)}</strong>
        </div>
        <button class="btn small" data-add="${p.id}">Add to cart</button>
      </div>
    `).join("");

    productGrid.querySelectorAll("[data-add]").forEach(btn=>{
      btn.addEventListener("click", ()=>{
        const pid = btn.getAttribute("data-add");
        addToCart(shop.id, pid, 1);
      });
    });
  }

  /********************
   * CART
   ********************/
  const cartEl = $("#cart");
  const cartItemsEl = $("#cartItems");
  const cartTotalEl = $("#cartTotal");
  const cartClose = $("#cartClose");
  const checkoutBtn = $("#checkoutBtn");

  let cart = []; // [{shopId, productId, qty}]; cart locked to current shop

  function addToCart(shopId, productId, qty){
    const shop = state.shops.find(s=>s.id===shopId);
    const product = shop?.products.find(p=>p.id===productId);
    if(!product){ toast("Product not found"); return; }
    // Enforce single-shop cart
    if(cart.length && cart[0].shopId !== shopId){ cart = []; }
    const line = cart.find(l=>l.productId===productId);
    if(line){ line.qty += qty; } else { cart.push({shopId, productId, qty}); }
    renderCart();
    cartEl.hidden=false;
    toast(`Added ${product.name}`);
  }

  function renderCart(){
    if(cart.length===0){
      cartItemsEl.innerHTML = `<div class="hint">Your cart is empty.</div>`;
      cartTotalEl.textContent = money(0);
      return;
    }
    const shop = state.shops.find(s=>s.id===cart[0].shopId);
    cartItemsEl.innerHTML = cart.map(line=>{
      const p = shop.products.find(pp=>pp.id===line.productId);
      const subtotal = (p?.price||0) * line.qty;
      return `
        <div class="item">
          <div>
            <div><strong>${p?.name || "Item"}</strong></div>
            <div class="hint">${money(p?.price)} × ${line.qty}</div>
          </div>
          <div class="actions">
            <button class="icon-btn" data-qty="${line.productId}">−</button>
            <button class="icon-btn" data+="${line.productId}">+</button>
            <button class="icon-btn" data-rm="${line.productId}">Delete</button>
            <div style="min-width:80px;text-align:right"><strong>${money(subtotal)}</strong></div>
          </div>
        </div>
      `;
    }).join("");

    // Bind qty buttons
    cartItemsEl.querySelectorAll("[data-qty]").forEach(b=>{
      b.addEventListener("click", ()=>{
        const pid=b.getAttribute("data-qty");
        const ln=cart.find(l=>l.productId===pid);
        if(!ln) return;
        ln.qty = Math.max(0, ln.qty-1);
        if(ln.qty===0) cart = cart.filter(l=>l!==ln);
        renderCart();
      });
    });
    cartItemsEl.querySelectorAll("[data\\+]").forEach(b=>{
      b.addEventListener("click", ()=>{
        const pid=b.getAttribute("data+");
        const ln=cart.find(l=>l.productId===pid);
        if(!ln) return;
        ln.qty += 1;
        renderCart();
      });
    });
    cartItemsEl.querySelectorAll("[data-rm]").forEach(b=>{
      b.addEventListener("click", ()=>{
        const pid=b.getAttribute("data-rm");
        cart = cart.filter(l=>l.productId!==pid);
        renderCart();
      });
    });

    // Total
    const total = cart.reduce((sum, ln)=>{
      const p = state.shops.find(s=>s.id===ln.shopId)?.products.find(pp=>pp.id===ln.productId);
      return sum + (p?.price||0)*ln.qty;
    }, 0);
    cartTotalEl.textContent = money(total);
  }

  cartClose.addEventListener("click", ()=> cartEl.hidden=true);

  checkoutBtn.addEventListener("click", ()=>{
    if(cart.length===0) return toast("Cart is empty");
    const shop = state.shops.find(s=>s.id===cart[0].shopId);
    showCheckout(shop);
  });

  /********************
   * CHECKOUT + PAYMENT
   ********************/
  function showCheckout(shop){
    openModal("Checkout", el=>{
      el.innerHTML = `
        <div class="grid slim">
          <div class="card">
            <h3>Customer Details</h3>
            <div class="row gap wrap">
              <input id="cusName" placeholder="Full Name (21+)" />
              <input id="cusPhone" placeholder="Phone" />
              <input id="cusAddress" placeholder="Delivery Address" />
            </div>
            <p class="hint">You must be 21+. ID will be checked on delivery.</p>
          </div>
          <div class="card">
            <h3>Payment</h3>
            <div class="row gap wrap">
              <label><input type="radio" name="pay" value="cashapp" checked> Cash App</label>
              <label><input type="radio" name="pay" value="card"> Card (Shop Link)</label>
              <label><input type="radio" name="pay" value="cod"> Pay on Delivery</label>
            </div>
            <div id="payArea" class="item" style="margin-top:10px"></div>
          </div>
        </div>
        <div class="row space" style="margin-top:12px">
          <div class="hint">Shop: <strong>${shop.name}</strong></div>
          <div><strong>Total: ${cartTotalEl.textContent}</strong></div>
        </div>
        <div class="row gap" style="margin-top:10px; justify-content:flex-end">
          <button id="btnPlaceOrder" class="btn primary">Place Order</button>
        </div>
      `;

      const payArea = el.querySelector("#payArea");
      function renderPay(){
        const method = el.querySelector('input[name="pay"]:checked')?.value;
        const total = getCartTotal();
        if(method==="cashapp"){
          const tag = shop.cashTag || CONFIG.cashTagFallback;
          const note = encodeURIComponent(`Order ${new Date().toISOString().slice(0,10)}`);
          const cashUrl = `https://cash.app/$${encodeURIComponent(tag)}?amount=${encodeURIComponent(total.toFixed(2))}&note=${note}`;
          const qrUrl = `https://api.qrserver.com/v1/create-qr-code/?size=220x220&data=${encodeURIComponent(cashUrl)}`;
          payArea.innerHTML = `
            <div>
              <div class="hint">Scan to pay via Cash App ($${tag}) or tap to open:</div>
              <a href="${cashUrl}" target="_blank" class="btn light" style="margin:6px 0">Open Cash App</a>
              <div style="margin-top:8px"><img src="${qrUrl}" alt="Cash App QR" /></div>
            </div>`;
        } else if(method==="card"){
          if(shop.paymentLink){
            payArea.innerHTML = `
              <div>
                <div class="hint">Pay securely with the shop's processor:</div>
                <a href="${shop.paymentLink}" target="_blank" class="btn light">Open Payment Link</a>
              </div>`;
          } else {
            payArea.innerHTML = `<div class="hint">This shop hasn't set a card link yet. Choose Cash App or Pay on Delivery.</div>`;
          }
        } else {
          payArea.innerHTML = `<div class="hint">You will pay at delivery. Please have your ID ready.</div>`;
        }
      }
      renderPay();
      el.querySelectorAll('input[name="pay"]').forEach(r=>r.addEventListener('change', renderPay));

      el.querySelector("#btnPlaceOrder").addEventListener("click", ()=>{
        const name = el.querySelector("#cusName").value.trim();
        const phone = el.querySelector("#cusPhone").value.trim();
        const address = el.querySelector("#cusAddress").value.trim();
        const method = el.querySelector('input[name="pay"]:checked')?.value || "cod";
        if(!name || !phone || !address) return toast("Fill name, phone, address");

        const order = {
          id: "ORD-" + Math.random().toString(36).slice(2,7).toUpperCase(),
          shopId: shop.id,
          items: cart.map(l => ({ productId: l.productId, qty: l.qty })),
          total: getCartTotal(),
          status: "placed", // placed -> accepted -> out_for_delivery -> delivered
          paymentMethod: method,
          customer: { name, phone, address },
          createdAt: new Date().toISOString(),
          driverId: null
        };
        state.orders.unshift(order);
        save();
        cart = [];
        renderCart();
        closeModal();
        toast(`Order ${order.id} placed!`);
      });
    });
  }

  function getCartTotal(){
    return cart.reduce((sum, ln)=>{
      const p = state.shops.find(s=>s.id===ln.shopId)?.products.find(pp=>pp.id===ln.productId);
      return sum + (p?.price||0)*ln.qty;
    }, 0);
  }

  /********************
   * SHOP OWNER
   ********************/
  const ownerShopSelect = $("#ownerShopSelect");
  const ownerPin = $("#ownerPin");
  $("#ownerLoginBtn").addEventListener("click", ownerLogin);
  $("#btnOwnerLogout")?.addEventListener("click", ownerLogout);

  let currentOwnerShopId = null;

  function renderShopLogin(){
    ownerShopSelect.innerHTML = state.shops.map(s => `<option value="${s.id}">${s.name}</option>`).join("");
    $("#shopLogin").hidden = !true;
    $("#shopDashboard").hidden = true;
  }

  function ownerLogin(){
    const shopId = ownerShopSelect.value;
    const pin = ownerPin.value.trim();
    const shop = state.shops.find(s=>s.id===shopId);
    if(!shop) return toast("Select a shop");
    if(pin !== shop.ownerPin) { toast("Wrong PIN"); return; }
    currentOwnerShopId = shopId;
    ownerPin.value="";
    $("#shopLogin").hidden = true;
    $("#shopDashboard").hidden = false;
    $("#shopDashTitle").textContent = `${shop.name} — Dashboard`;
    renderOwnerProducts();
    renderOwnerOrders();
  }

  function ownerLogout(){
    currentOwnerShopId = null;
    $("#shopLogin").hidden = false;
    $("#shopDashboard").hidden = true;
  }

  function renderOwnerProducts(){
    const shop = state.shops.find(s=>s.id===currentOwnerShopId);
    const wrap = $("#ownerProducts");
    if(!shop){ wrap.innerHTML=""; return;}
    if(shop.products.length===0){
      wrap.innerHTML = `<div class="card"><div class="hint">No products yet. Click “+ Product”.</div></div>`;
      return;
    }
    wrap.innerHTML = shop.products.map(p=>`
      <div class="product">
        <img src="${p.image || ''}" alt="">
        <div class="title">${p.name}</div>
        <div class="meta">
          <span>${p.category || ''}</span>
          <strong>${money(p.price)}</strong>
        </div>
        <div class="row gap">
          <span class="badge ${p.active?'':'muted'}">${p.active?'Active':'Hidden'}</span>
          <span class="badge ${p.stock>0?'':'warn'}">${p.stock>0? ('Stock '+p.stock):'Out'}</span>
        </div>
        <div class="row gap" style="margin-top:6px">
          <button class="btn small light" data-edit="${p.id}">Edit</button>
          <button class="btn small danger" data-del="${p.id}">Delete</button>
        </div>
      </div>
    `).join("");

    wrap.querySelectorAll("[data-edit]").forEach(b=>{
      b.addEventListener("click", ()=> editProduct(b.getAttribute("data-edit")));
    });
    wrap.querySelectorAll("[data-del]").forEach(b=>{
      b.addEventListener("click", ()=>{
        const pid=b.getAttribute("data-del");
        const shop = state.shops.find(s=>s.id===currentOwnerShopId);
        shop.products = shop.products.filter(p=>p.id!==pid);
        save(); renderOwnerProducts(); toast("Deleted");
      });
    });
  }

  function editProduct(productId){
    const shop = state.shops.find(s=>s.id===currentOwnerShopId);
    const p = shop.products.find(pp=>pp.id===productId) || { id:id(), name:"", price:0, image:"", category:"", stock:0, active:true };
    openModal(p?.name ? "Edit Product":"New Product", el=>{
      el.innerHTML = `
        <div class="grid slim">
          <div class="card">
            <div class="row gap wrap">
              <input id="pName" placeholder="Name" value="${escapeHtml(p.name)}" />
              <input id="pPrice" type="number" step="0.01" placeholder="Price" value="${p.price}" />
              <input id="pCategory" placeholder="Category" value="${escapeHtml(p.category||'')}" />
              <input id="pStock" type="number" placeholder="Stock" value="${p.stock}" />
            </div>
            <input id="pImage" placeholder="Image URL" value="${escapeHtml(p.image||'')}" style="margin-top:8px" />
            <div class="row gap" style="margin-top:8px">
              <label><input id="pActive" type="checkbox" ${p.active?'checked':''}> Active</label>
            </div>
          </div>
          <div class="card">
            <h3>Preview</h3>
            <div class="product">
              <img id="previewImg" src="${p.image||''}">
              <div class="title" id="previewName">${escapeHtml(p.name)||'Name'}</div>
              <div class="meta"><span id="previewCat">${escapeHtml(p.category||'')}</span><strong id="previewPrice">${money(p.price||0)}</strong></div>
            </div>
          </div>
        </div>
        <div class="row gap" style="justify-content:flex-end; margin-top:10px">
          <button id="btnSaveProduct" class="btn primary">Save</button>
        </div>
      `;
      // live preview
      const iName = el.querySelector("#pName");
      const iPrice = el.querySelector("#pPrice");
      const iCat = el.querySelector("#pCategory");
      const iImg = el.querySelector("#pImage");
      [iName,iPrice,iCat,iImg].forEach(inp=> inp.addEventListener("input", ()=>{
        el.querySelector("#previewName").textContent = iName.value || "Name";
        el.querySelector("#previewPrice").textContent = money(parseFloat(iPrice.value||"0"));
        el.querySelector("#previewCat").textContent = iCat.value;
        el.querySelector("#previewImg").src = iImg.value;
      }));

      el.querySelector("#btnSaveProduct").addEventListener("click", ()=>{
        const data = {
          id: p.id || id(),
          name: iName.value.trim(),
          price: parseFloat(iPrice.value||"0"),
          category: iCat.value.trim(),
          image: iImg.value.trim(),
          stock: parseInt(el.querySelector("#pStock").value||"0"),
          active: el.querySelector("#pActive").checked
        };
        if(!data.name) return toast("Name required");
        const existing = shop.products.find(x=>x.id===data.id);
        if(existing){ Object.assign(existing, data); } else { shop.products.unshift(data); }
        save(); closeModal(); renderOwnerProducts(); toast("Saved");
      });
    });
  }

  $("#btnAddProduct").addEventListener("click", ()=> editProduct(null));

  function renderOwnerOrders(){
    const shop = state.shops.find(s=>s.id===currentOwnerShopId);
    const wrap = $("#ownerOrders");
    const list = state.orders.filter(o=>o.shopId===shop.id);
    if(list.length===0){ wrap.innerHTML = `<div class="hint">No orders yet.</div>`; return; }
    wrap.innerHTML = list.map(o=>{
      const total = money(o.total);
      return `
        <div class="item">
          <div>
            <div><strong>${o.id}</strong> — <span class="badge">${o.status}</span></div>
            <div class="hint">${o.customer.name} • ${o.customer.phone} • ${o.customer.address}</div>
            <div class="hint">Payment: ${o.paymentMethod.toUpperCase()} • ${new Date(o.createdAt).toLocaleString()}</div>
            <div class="hint">Items: ${o.items.map(it=>{
              const p = shop.products.find(pp=>pp.id===it.productId);
              return `${p?.name||'Item'} × ${it.qty}`;
            }).join(", ")}</div>
          </div>
          <div class="actions">
            ${statusButtons(o.status).map(s=>`<button class="btn small light" data-status="${o.id}:${s}">${labelStatus(s)}</button>`).join("")}
          </div>
        </div>
      `;
    }).join("");

    wrap.querySelectorAll("[data-status]").forEach(b=>{
      b.addEventListener("click", ()=>{
        const [oid, next] = b.getAttribute("data-status").split(":");
        const order = state.orders.find(x=>x.id===oid);
        if(order){ order.status = next; save(); renderOwnerOrders(); toast(`Order ${oid} → ${next}`); }
      });
    });
  }

  function statusButtons(current){
    const flow = ["placed","accepted","out_for_delivery","delivered"];
    const idx = flow.indexOf(current);
    if(idx===-1) return [];
    if(idx < flow.length-1) return [flow[idx+1]];
    return [];
  }
  function labelStatus(s){
    return ({placed:"Accept", accepted:"Send Out", out_for_delivery:"Delivered", delivered:"Delivered"})[s] || s;
  }

  $("#btnShopSettings").addEventListener("click", ()=>{
    const shop = state.shops.find(s=>s.id===currentOwnerShopId);
    openModal("Shop Settings", el=>{
      el.innerHTML = `
        <div class="grid slim">
          <div class="card">
            <div class="row gap wrap">
              <input id="sName" value="${escapeHtml(shop.name)}" placeholder="Shop Name"/>
              <input id="sLogo" value="${escapeHtml(shop.logo||'')}" placeholder="Logo URL"/>
              <label><input id="sOpen" type="checkbox" ${shop.isOpen?'checked':''}> Open</label>
            </div>
            <div class="row gap wrap" style="margin-top:8px">
              <input id="sCash" value="${escapeHtml(shop.cashTag||'')}" placeholder="Cash App $cashtag (no $)"/>
              <input id="sPay" value="${escapeHtml(shop.paymentLink||'')}" placeholder="Card Payment Link (Stripe, etc.)"/>
            </div>
            <div class="row gap wrap" style="margin-top:8px">
              <input id="sPin" value="${escapeHtml(shop.ownerPin)}" placeholder="Owner PIN"/>
            </div>
          </div>
          <div class="card">
            <h3>Preview</h3>
            <div class="row gap">
              <img id="sLogoPrev" src="${shop.logo||''}" style="width:90px;height:90px;object-fit:cover;border-radius:12px;background:#0b0e16">
              <div>
                <div><strong id="sNamePrev">${escapeHtml(shop.name)}</strong></div>
                <div class="hint">Open: <span id="sOpenPrev">${shop.isOpen?'Yes':'No'}</span></div>
                <div class="hint">CashTag: $<span id="sCashPrev">${escapeHtml(shop.cashTag||CONFIG.cashTagFallback)}</span></div>
              </div>
            </div>
          </div>
        </div>
        <div class="row gap" style="justify-content:flex-end; margin-top:10px">
          <button id="btnSaveShop" class="btn primary">Save</button>
        </div>
      `;
      const sName = el.querySelector("#sName");
      const sLogo = el.querySelector("#sLogo");
      const sOpen = el.querySelector("#sOpen");
      const sCash = el.querySelector("#sCash");
      const sPay = el.querySelector("#sPay");
      const sPin = el.querySelector("#sPin");

      [sName,sLogo,sOpen,sCash].forEach(inp=> inp.addEventListener("input", ()=>{
        el.querySelector("#sNamePrev").textContent = sName.value || "Shop Name";
        el.querySelector("#sLogoPrev").src = sLogo.value;
        el.querySelector("#sOpenPrev").textContent = sOpen.checked ? "Yes" : "No";
        el.querySelector("#sCashPrev").textContent = sCash.value || CONFIG.cashTagFallback;
      }));

      el.querySelector("#btnSaveShop").addEventListener("click", ()=>{
        shop.name = sName.value.trim() || shop.name;
        shop.logo = sLogo.value.trim();
        shop.isOpen = sOpen.checked;
        shop.cashTag = sCash.value.trim();
        shop.paymentLink = sPay.value.trim();
        shop.ownerPin = sPin.value.trim() || shop.ownerPin;
        save();
        closeModal();
        $("#shopDashTitle").textContent = `${shop.name} — Dashboard`;
        // Update customer shop select if needed
        renderCustomer();
        toast("Settings saved");
      });
    });
  });

  /********************
   * DRIVER
   ********************/
  const driverName = $("#driverName");
  const driverPin = $("#driverPin");
  const driverLoginBtn = $("#driverLoginBtn");
  let currentDriverId = null;

  driverLoginBtn.addEventListener("click", ()=>{
    const name = driverName.value.trim();
    const pin = driverPin.value.trim();
    if(!name || !pin) return toast("Enter name & PIN");
    const drv = state.drivers.find(d=>d.name.toLowerCase()===name.toLowerCase() && d.pin===pin && d.active);
    if(!drv) return toast("Driver not found or wrong PIN");
    currentDriverId = drv.id;
    driverName.value = driverPin.value = "";
    $("#driverLogin").hidden = true;
    $("#driverDash").hidden = false;
    $("#driverDashTitle").textContent = `Driver — ${drv.name}`;
    renderDriverOrders();
  });

  $("#btnDriverLogout").addEventListener("click", ()=>{
    currentDriverId = null;
    $("#driverLogin").hidden = false;
    $("#driverDash").hidden = true;
  });

  function renderDriverLogin(){ /* placeholder to refresh UI */ }

  function renderDriverOrders(){
    const wrap = $("#driverOrders");
    const mine = state.orders.filter(o=>o.status==="accepted" || o.status==="out_for_delivery" || (o.status==="placed"));
    if(mine.length===0){ wrap.innerHTML = `<div class="hint">No orders right now.</div>`; return; }
    wrap.innerHTML = mine.map(o=>{
      const shop = state.shops.find(s=>s.id===o.shopId);
      const assigned = o.driverId ? state.drivers.find(d=>d.id===o.driverId)?.name : "Unassigned";
      const canClaim = !o.driverId;
      const isMine = o.driverId === currentDriverId;
      return `
        <div class="item">
          <div>
            <div><strong>${o.id}</strong> — ${shop?.name || 'Shop'}</div>
            <div class="hint">${o.customer.name} • ${o.customer.phone} • ${o.customer.address}</div>
            <div class="hint">Status: ${o.status} • Driver: ${assigned}</div>
            <div class="hint">Total: ${money(o.total)}</div>
          </div>
          <div class="actions">
            ${canClaim ? `<button class="btn small" data-claim="${o.id}">Claim</button>` : ""}
            ${isMine && o.status==="accepted" ? `<button class="btn small" data-go="${o.id}">Start Delivery</button>` : ""}
            ${isMine && o.status==="out_for_delivery" ? `<button class="btn small" data-done="${o.id}">Delivered</button>` : ""}
          </div>
        </div>
      `;
    }).join("");

    wrap.querySelectorAll("[data-claim]").forEach(b=>{
      b.addEventListener("click", ()=>{
        const o = state.orders.find(x=>x.id===b.getAttribute("data-claim"));
        if(!o) return;
        o.driverId = currentDriverId;
        if(o.status==="placed") o.status="accepted";
        save(); renderDriverOrders(); toast(`Claimed ${o.id}`);
      });
    });
    wrap.querySelectorAll("[data-go]").forEach(b=>{
      b.addEventListener("click", ()=>{
        const o = state.orders.find(x=>x.id===b.getAttribute("data-go"));
        if(!o) return;
        o.status="out_for_delivery";
        save(); renderDriverOrders(); toast(`On the way: ${o.id}`);
      });
    });
    wrap.querySelectorAll("[data-done]").forEach(b=>{
      b.addEventListener("click", ()=>{
        const o = state.orders.find(x=>x.id===b.getAttribute("data-done"));
        if(!o) return;
        o.status="delivered";
        save(); renderDriverOrders(); toast(`Delivered: ${o.id}`);
      });
    });
  }

  /********************
   * ADMIN
   ********************/
  $("#adminLoginBtn").addEventListener("click", ()=>{
    if($("#adminPin").value.trim() !== CONFIG.adminPin){ toast("Wrong admin PIN"); return; }
    $("#adminPin").value="";
    $("#adminLogin").hidden = true;
    $("#adminDash").hidden = false;
    renderAdmin();
  });
  $("#btnAdminLogout").addEventListener("click", ()=>{
    $("#adminLogin").hidden = false;
    $("#adminDash").hidden = true;
  });

  $("#btnNewShop").addEventListener("click", ()=>{
    openModal("New Shop", el=>{
      el.innerHTML = `
        <div class="row gap wrap">
          <input id="nName" placeholder="Shop Name" />
          <input id="nLogo" placeholder="Logo URL" />
          <input id="nPin" placeholder="Owner PIN" />
        </div>
        <div class="row gap" style="margin-top:10px; justify-content:flex-end">
          <button id="nCreate" class="btn">Create</button>
        </div>
      `;
      el.querySelector("#nCreate").addEventListener("click", ()=>{
        const name = el.querySelector("#nName").value.trim();
        const logo = el.querySelector("#nLogo").value.trim();
        const pin = el.querySelector("#nPin").value.trim() || "0000";
        if(!name) return toast("Name required");
        state.shops.push({ id:id(), name, isOpen:true, logo, cashTag:"", paymentLink:"", ownerPin:pin, products:[] });
        save(); closeModal(); renderAdmin(); renderCustomer(); toast("Shop created");
      });
    });
  });

  $("#btnExport").addEventListener("click", ()=>{
    $("#backupArea").value = JSON.stringify(state, null, 2);
    toast("Data exported below");
  });
  $("#btnImport").addEventListener("click", ()=>{
    try{
      const data = JSON.parse($("#backupArea").value);
      state = data; save();
      renderAdmin(); renderCustomer(); toast("Imported");
    }catch{ toast("Invalid JSON"); }
  });

  function renderAdmin(){
    // Shops
    $("#adminShops").innerHTML = state.shops.map(s=>`
      <div class="item">
        <div>
          <div><strong>${s.name}</strong> — <span class="badge ${s.isOpen?'':'warn'}">${s.isOpen?'Open':'Closed'}</span></div>
          <div class="hint">CashTag: $${s.cashTag || '—'} • Card Link: ${s.paymentLink ? '✓' : '—'}</div>
        </div>
        <div class="actions">
          <button class="btn small light" data-impersonate="${s.id}">Impersonate Owner</button>
          <button class="btn small light" data-toggle="${s.id}">${s.isOpen?'Close':'Open'}</button>
          <button class="btn small danger" data-delshop="${s.id}">Delete</button>
        </div>
      </div>
    `).join("");

    $("#adminShops").querySelectorAll("[data-toggle]").forEach(b=>{
      b.addEventListener("click", ()=>{
        const s = state.shops.find(x=>x.id===b.getAttribute("data-toggle"));
        s.isOpen = !s.isOpen; save(); renderAdmin(); renderCustomer();
      });
    });
    $("#adminShops").querySelectorAll("[data-delshop]").forEach(b=>{
      b.addEventListener("click", ()=>{
        const idd = b.getAttribute("data-delshop");
        if(!confirm("Delete this shop?")) return;
        state.shops = state.shops.filter(x=>x.id!==idd);
        state.orders = state.orders.filter(o=>o.shopId!==idd);
        save(); renderAdmin(); renderCustomer();
      });
    });
    $("#adminShops").querySelectorAll("[data-impersonate]").forEach(b=>{
      b.addEventListener("click", ()=>{
        currentOwnerShopId = b.getAttribute("data-impersonate");
        $(".tab[data-view='shop']").click();
        $("#shopLogin").hidden = true;
        $("#shopDashboard").hidden = false;
        $("#shopDashTitle").textContent = `${state.shops.find(s=>s.id===currentOwnerShopId)?.name} — Dashboard (Impersonated)`;
        renderOwnerProducts(); renderOwnerOrders();
        toast("Impersonating owner");
      });
    });

    // Orders
    $("#adminOrders").innerHTML = state.orders.map(o=>{
      const shop = state.shops.find(s=>s.id===o.shopId);
      return `
        <div class="item">
          <div>
            <div><strong>${o.id}</strong> — ${shop?.name||'Shop'} — <span class="badge">${o.status}</span></div>
            <div class="hint">${o.customer.name} • ${o.customer.phone} • ${o.customer.address}</div>
            <div class="hint">Payment: ${o.paymentMethod} • ${new Date(o.createdAt).toLocaleString()} • Total: ${money(o.total)}</div>
          </div>
          <div class="actions">
            <button class="btn small light" data-cancel="${o.id}">Cancel</button>
          </div>
        </div>
      `;
    }).join("") || `<div class="hint">No orders yet.</div>`;

    $("#adminOrders").querySelectorAll("[data-cancel]").forEach(b=>{
      b.addEventListener("click", ()=>{
        const o = state.orders.find(x=>x.id===b.getAttribute("data-cancel"));
        if(o){ o.status="canceled"; save(); renderAdmin(); toast(`Canceled ${o.id}`); }
      });
    });

    // Drivers
    $("#adminDrivers").innerHTML = state.drivers.map(d=>`
      <div class="item">
        <div>
          <div><strong>${d.name}</strong> — <span class="badge ${d.active?'':'warn'}">${d.active?'Active':'Inactive'}</span></div>
          <div class="hint">PIN: ${d.pin}</div>
        </div>
        <div class="actions">
          <button class="btn small light" data-toggle-driver="${d.id}">${d.active?'Deactivate':'Activate'}</button>
          <button class="btn small" data-edit-driver="${d.id}">Edit</button>
          <button class="btn small danger" data-del-driver="${d.id}">Delete</button>
        </div>
      </div>
    `).join("") + `
      <div class="row gap" style="margin-top:8px">
        <input id="newDrvName" placeholder="Driver Name" />
        <input id="newDrvPin" placeholder="Driver PIN" />
        <button id="addDriver" class="btn">Add Driver</button>
      </div>
    `;

    $("#addDriver").addEventListener("click", ()=>{
      const name = $("#newDrvName").value.trim();
      const pin = $("#newDrvPin").value.trim();
      if(!name || !pin) return toast("Enter name & PIN");
      state.drivers.push({ id:id(), name, pin, active:true });
      save(); renderAdmin(); toast("Driver added");
    });

    $("#adminDrivers").querySelectorAll("[data-toggle-driver]").forEach(b=>{
      b.addEventListener("click", ()=>{
        const d = state.drivers.find(x=>x.id===b.getAttribute("data-toggle-driver"));
        d.active = !d.active; save(); renderAdmin();
      });
    });
    $("#adminDrivers").querySelectorAll("[data-edit-driver]").forEach(b=>{
      b.addEventListener("click", ()=>{
        const d = state.drivers.find(x=>x.id===b.getAttribute("data-edit-driver"));
        openModal("Edit Driver", el=>{
          el.innerHTML = `
            <div class="row gap wrap">
              <input id="drvName" value="${escapeHtml(d.name)}" />
              <input id="drvPin" value="${escapeHtml(d.pin)}" />
            </div>
            <div class="row gap" style="justify-content:flex-end;margin-top:10px">
              <button id="saveDrv" class="btn">Save</button>
            </div>
          `;
          el.querySelector("#saveDrv").addEventListener("click", ()=>{
            d.name = el.querySelector("#drvName").value.trim() || d.name;
            d.pin = el.querySelector("#drvPin").value.trim() || d.pin;
            save(); closeModal(); renderAdmin(); toast("Saved");
          });
        });
      });
    });
    $("#adminDrivers").querySelectorAll("[data-del-driver]").forEach(b=>{
      b.addEventListener("click", ()=>{
        const idd = b.getAttribute("data-del-driver");
        state.drivers = state.drivers.filter(x=>x.id!==idd);
        state.orders.forEach(o=>{ if(o.driverId===idd) o.driverId=null; });
        save(); renderAdmin();
      });
    });
  }

  /********************
   * UTIL: MODAL
   ********************/
  const modal = $("#modal");
  const modalBody = $("#modalBody");
  const modalTitle = $("#modalTitle");
  $("#modalClose").addEventListener("click", closeModal);
  function openModal(title, render){
    modalTitle.textContent = title;
    modalBody.innerHTML = "";
    modal.showModal();
    render?.(modalBody);
  }
  function closeModal(){ modal.close(); }

  function escapeHtml(str=""){
    return str.replace(/[&<>"']/g, s=>({ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"}[s]));
  }

  /********************
   * START
   ********************/
  showView("customer");
  renderCart();
});
