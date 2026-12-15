/* Happy Hippie Headshop Delivery - Front-end MVP (localStorage) */
const $ = s=>document.querySelector(s); const $$=s=>document.querySelectorAll(s);
const fmt=n=>`$${(+n).toFixed(2)}`; const uid=()=>Math.random().toString(36).slice(2,10);
const nowISO=()=>new Date().toISOString();
function toast(m,ms=1800){const t=$('#toast');t.textContent=m;t.classList.remove('hidden');setTimeout(()=>t.classList.add('hidden'),ms)}
function save(k,v){localStorage.setItem(k,JSON.stringify(v))}
function load(k,f){const v=localStorage.getItem(k); if(!v) return f; try{return JSON.parse(v)}catch{return f}}
const K={session:'hh_session',products:'hh_products',orders:'hh_orders',users:'hh_users',stores:'hh_stores'};
function seed(){if(load(K.products,null))return; const demoP=[
  {id:uid(),storeName:'Happy Hippie HQ',name:'Hemp Flower 3.5g',price:29.99,category:'Flower',desc:'Smooth & legal hemp-derived flower.',inStock:true},
  {id:uid(),storeName:'Happy Hippie HQ',name:'Delta-8 Gummies 500mg',price:39,category:'Gummies',desc:'Assorted flavors. 18+ legal hemp.',inStock:true},
  {id:uid(),storeName:'Happy Hippie HQ',name:'510 Vape Cart',price:34.99,category:'Vapes',desc:'Fits standard 510 batteries.',inStock:true},
  {id:uid(),storeName:'Sunrise Headshop',name:'Glass Spoon Pipe',price:19.95,category:'Glass',desc:'Durable, colorful, perfect size.',inStock:true},
  {id:uid(),storeName:'Sunrise Headshop',name:'Grinder (4-piece)',price:24.5,category:'Accessories',desc:'Aluminum teeth, kief catcher.',inStock:true},
]; save(K.products,demoP); save(K.orders,[]);
save(K.users,[{id:uid(),name:'Driver Dan',role:'Driver',phone:'555-2410'},{id:uid(),name:'Driver Sky',role:'Driver',phone:'555-7782'}]);
save(K.stores,['Happy Hippie HQ','Sunrise Headshop'])}
seed();
let session = load(K.session,null);
function setSession(s){session=s; save(K.session,s); refreshRoleVisibility(); refreshProfile()}
function logout(){localStorage.removeItem(K.session); session=null; showView('auth'); $('.admin-only').style.display='none'; $('.driver-only').style.display='none'}
function refreshRoleVisibility(){const a=$$('.admin-only'), d=$$('.driver-only'); if(!session){a.forEach(b=>b.style.display='none');d.forEach(b=>b.style.display='none');return}
 a.forEach(b=>b.style.display=session.role==='Admin'?'':'none'); d.forEach(b=>b.style.display=session.role==='Driver'?'':'none')}
function initAgeGate(){const ok=load('hh_age_ok',false); if(!ok) $('#ageGate').classList.remove('hidden');
  $('#ageYes').onclick=()=>{save('hh_age_ok',true);$('#ageGate').classList.add('hidden');toast('Welcome!')};
  $('#ageNo').onclick=()=>toast('18+ required.')}
function showView(id){$$('.view').forEach(v=>v.classList.add('hidden')); if(id) $(`#${id}`).classList.remove('hidden')}
function setActiveNav(id){$$('#nav .nav-btn').forEach(b=>b.classList.toggle('alt', b.dataset.view===id))}
function refreshStoreFilters(){const stores=load(K.stores,[]); const el=$('#storeFilter'); el.innerHTML=`<option value="All Stores">All Stores</option>`+stores.map(s=>`<option>${s}</option>`).join('')}
function getFilteredProducts(){let items=load(K.products,[]); const s=$('#storeFilter').value||'All Stores'; const c=$('#catFilter').value||'All'; const q=($('#searchInput').value||'').toLowerCase().trim();
  if(s!=='All Stores') items=items.filter(p=>p.storeName===s); if(c!=='All') items=items.filter(p=>p.category===c); if(q) items=items.filter(p=>[p.name,p.desc,p.category,p.storeName].join(' ').toLowerCase().includes(q)); return items}
function renderCatalog(){const grid=$('#catalog'); const items=getFilteredProducts(); if(!items.length){grid.innerHTML='<div class="empty">No products match those filters.</div>';return}
  grid.innerHTML=items.map(p=>`<div class="card-prod"><div class="prod-img">🛍️</div>
    <div class="row" style="justify-content:space-between;"><div><strong>${p.name}</strong><br><span class="muted">${p.storeName} • ${p.category}</span></div><div class="price">${fmt(p.price)}</div></div>
    <div class="muted">${p.desc||''}</div><div class="row" style="justify-content:space-between;"><span class="badge ${p.inStock?'sec':''}">${p.inStock?'In Stock':'Out of Stock'}</span>
    <button class="btn" data-add="${p.id}" ${p.inStock?'':'disabled'}>Add to Cart</button></div></div>`).join('');
  grid.querySelectorAll('button[data-add]').forEach(b=> b.onclick=()=>addToCart(b.dataset.add))}
function getCart(){if(!session) return {items:[]}; return load(`hh_cart_${session.name}`, {items:[]})}
function saveCart(c){save(`hh_cart_${session.name}`, c); updateCartCount()}
function updateCartCount(){const c=getCart(); const n=c.items.reduce((s,i)=>s+i.qty,0); $('#cartCount').textContent=n}
function addToCart(id){const products=load(K.products,[]); const p=products.find(x=>x.id===id); if(!p) return; const cart=getCart(); const same=cart.items.every(i=>products.find(x=>x.id===i.productId)?.storeName===p.storeName);
  if(cart.items.length && !same){toast('Cart limited to one store at a time. Clear cart to switch stores.'); return}
  const ex=cart.items.find(i=>i.productId===id); if(ex) ex.qty+=1; else cart.items.push({productId:p.id,name:p.name,price:p.price,qty:1,storeName:p.storeName}); saveCart(cart); toast('Added to cart')}
function renderCart(){const wrap=$('#cartList'), empty=$('#cartEmpty'); const cart=getCart(); if(!cart.items.length){wrap.innerHTML=''; empty.classList.remove('hidden'); $('#cartSubtotal').textContent=fmt(0); return}
  empty.classList.add('hidden'); wrap.innerHTML=cart.items.map(i=>`<div class="item"><div class="meta"><div><strong>${i.name}</strong></div><div class="muted">${i.storeName}</div><div>${fmt(i.price)}</div></div>
  <div class="qty"><button class="btn" data-dec="${i.productId}">−</button><span>${i.qty}</span><button class="btn" data-inc="${i.productId}">+</button><button class="btn danger" data-rem="${i.productId}">Remove</button></div></div>`).join('');
  wrap.querySelectorAll('button[data-inc]').forEach(b=> b.onclick=()=>changeQty(b.dataset.inc, +1));
  wrap.querySelectorAll('button[data-dec]').forEach(b=> b.onclick=()=>changeQty(b.dataset.dec, -1));
  wrap.querySelectorAll('button[data-rem]').forEach(b=> b.onclick=()=>removeFromCart(b.dataset.rem));
  const subtotal=getCart().items.reduce((s,i)=>s+i.price*i.qty,0); $('#cartSubtotal').textContent=fmt(subtotal)}
function changeQty(pid, d){const c=getCart(); const it=c.items.find(i=>i.productId===pid); if(!it) return; it.qty+=d; if(it.qty<=0) c.items=c.items.filter(i=>i.productId!==pid); saveCart(c); renderCart()}
function removeFromCart(pid){const c=getCart(); c.items=c.items.filter(i=>i.productId!==pid); saveCart(c); renderCart()}
function placeOrder(){const cart=getCart(); if(!session||!cart.items.length) return toast('Cart is empty'); const addr=$('#checkoutAddress').value.trim(); if(!addr) return toast('Add a delivery address');
  const pay=$('#payMethod').value; const storeName=cart.items[0].storeName; const total=cart.items.reduce((s,i)=>s+i.price*i.qty,0); const orders=load(K.orders,[]);
  orders.push({id:uid(),storeName,customerId:session.id,customerName:session.name,address:addr,payment:pay,status:'Pending',items:cart.items.map(i=>({productId:i.productId,name:i.name,price:i.price,qty:i.qty})),total,driverId:null,createdAt:nowISO()});
  save(K.orders,orders); saveCart({items:[]}); $('#checkoutAddress').value=''; updateCartCount(); toast('Order placed!'); showView('orders'); renderOrdersCustomer()}
function renderOrdersCustomer(){const list=$('#orderList'), empty=$('#ordersEmpty'); const orders=load(K.orders,[]).filter(o=>o.customerName===session?.name); if(!orders.length){empty.classList.remove('hidden'); list.innerHTML=''; return}
  empty.classList.add('hidden'); list.innerHTML=orders.slice().reverse().map(o=>`<div class="item"><div class="meta"><div><strong>${o.storeName}</strong> • ${new Date(o.createdAt).toLocaleString()}</div><div class="muted">${o.items.map(i=>`${i.qty}× ${i.name}`).join(', ')}</div><div><span class="badge">${o.status}</span></div></div><div class="price">${fmt(o.total)}</div></div>`).join('')}
let editingProductId=null; function ensureStoreKnown(n){const s=load(K.stores,[]); if(!s.includes(n)){s.push(n); save(K.stores,s); refreshStoreFilters()}}
function renderAdminProducts(){const store=session?.storeName; const items=load(K.products,[]).filter(p=>p.storeName===store); const list=$('#adminProductList'); if(!items.length){list.innerHTML='<div class="empty">No products yet. Click “New Product”.</div>'; return}
  list.innerHTML=items.map(p=>`<div class="item"><div class="meta"><div><strong>${p.name}</strong> • ${p.category}</div><div class="muted">${p.storeName}</div><div>${fmt(p.price)} • ${p.inStock?'In Stock':'Out of Stock'}</div></div>
  <div class="row"><button class="btn" data-edit="${p.id}">Edit</button><button class="btn danger" data-del="${p.id}">Delete</button></div></div>`).join('');
  list.querySelectorAll('button[data-edit]').forEach(b=> b.onclick=()=>openProductModal(b.dataset.edit));
  list.querySelectorAll('button[data-del]').forEach(b=> b.onclick=()=>deleteProduct(b.dataset.del))}
function openProductModal(id=null){editingProductId=id; const m=$('#prodModal'); m.classList.remove('hidden'); $('#prodModalTitle').textContent=id?'Edit Product':'New Product'; const p=id?load(K.products,[]).find(x=>x.id===id):null;
  $('#pmName').value=p?.name||''; $('#pmPrice').value=p?.price??''; $('#pmCat').value=p?.category||'Flower'; $('#pmDesc').value=p?.desc||''; $('#pmStock').value=p?.inStock?'true':'false'}
function saveProduct(){const name=$('#pmName').value.trim(); const price=parseFloat($('#pmPrice').value||'0'); const cat=$('#pmCat').value; const desc=$('#pmDesc').value.trim(); const inStock=$('#pmStock').value==='true'; if(!name) return toast('Name required');
  const arr=load(K.products,[]); if(editingProductId){const i=arr.findIndex(x=>x.id===editingProductId); if(i>-1){arr[i]={...arr[i],name,price,category:cat,desc,inStock}}} else {arr.push({id:uid(),storeName:session.storeName,name,price,category:cat,desc,inStock}); ensureStoreKnown(session.storeName)}
  save(K.products,arr); $('#prodModal').classList.add('hidden'); renderAdminProducts(); renderCatalog(); toast('Saved')}
function deleteProduct(id){const arr=load(K.products,[]); save(K.products,arr.filter(x=>x.id!==id)); renderAdminProducts(); renderCatalog(); toast('Deleted')}
$('#pmSave').onclick=saveProduct; $('#pmCancel').onclick=()=>{$('#prodModal').classList.add('hidden'); editingProductId=null};
$('#newProductBtn')?.addEventListener('click',()=>openProductModal());
function renderAdminOrders(){const store=session?.storeName; const orders=load(K.orders,[]).filter(o=>o.storeName===store).slice().reverse(); const list=$('#adminOrderList'); if(!orders.length){list.innerHTML='<div class="empty">No orders yet.</div>'; return}
  const drivers=load(K.users,[]).filter(u=>u.role==='Driver'); list.innerHTML=orders.map(o=>{const dn=o.driverId?(load(K.users,[]).find(u=>u.id===o.driverId)?.name||'—'):'—';
    return `<div class="item"><div class="meta"><div><strong>${o.customerName}</strong> • ${new Date(o.createdAt).toLocaleString()}</div><div class="muted">${o.address}</div><div>${o.items.map(i=>`${i.qty}× ${i.name}`).join(', ')}</div><div>Status: <span class="badge">${o.status}</span></div><div>Driver: <strong>${dn}</strong></div></div>
    <div class="meta"><select class="input small" data-assign="${o.id}"><option value="">Assign driver…</option>${drivers.map(d=>`<option value="${d.id}" ${o.driverId===d.id?'selected':''}>${d.name}</option>`).join('')}</select>
    <div class="row"><button class="btn" data-status="${o.id}|Accepted">Accept</button><button class="btn" data-status="${o.id}|Out for Delivery">Out</button><button class="btn ok" data-status="${o.id}|Completed">Complete</button><button class="btn danger" data-status="${o.id}|Canceled">Cancel</button></div>
    <div class="price" style="text-align:right">${fmt(o.total)}</div></div></div>`}).join('');
  list.querySelectorAll('select[data-assign]').forEach(s=> s.onchange=()=>{const id=s.dataset.assign; const v=s.value||null; const orders=load(K.orders,[]); const i=orders.findIndex(x=>x.id===id); if(i>-1){orders[i].driverId=v; save(K.orders,orders); toast('Driver assigned'); renderAdminOrders()}});
  list.querySelectorAll('button[data-status]').forEach(b=> b.onclick=()=>{const [id,status]=b.dataset.status.split('|'); const orders=load(K.orders,[]); const i=orders.findIndex(x=>x.id===id); if(i>-1){orders[i].status=status; save(K.orders,orders); toast(`Status → ${status}`); renderAdminOrders(); renderOrdersCustomer(); renderDriver()}})}
$('#exportBtn')?.addEventListener('click',()=>{const blob={products:load(K.products,[]),orders:load(K.orders,[]),users:load(K.users,[]),stores:load(K.stores,[])}; $('#exportArea').value=JSON.stringify(blob,null,2); toast('Export ready')});
$('#importBtn')?.addEventListener('click',()=>{try{const data=JSON.parse($('#importArea').value||'{}'); if(data.products) save(K.products,data.products); if(data.orders) save(K.orders,data.orders); if(data.users) save(K.users,data.users); if(data.stores) save(K.stores,data.stores); toast('Imported'); refreshStoreFilters(); renderCatalog(); renderOrdersCustomer(); if(session?.role==='Admin'){renderAdminProducts();renderAdminOrders()} if(session?.role==='Driver'){renderDriver()}}catch(e){toast('Invalid JSON')}});
function renderDriver(){const wrap=$('#driverList'), empty=$('#driverEmpty'); if(!session) return; const my=load(K.orders,[]).filter(o=>o.driverId===session.id).slice().reverse(); if(!my.length){wrap.innerHTML=''; empty.classList.remove('hidden'); return}
  empty.classList.add('hidden'); wrap.innerHTML=my.map(o=>`<div class="item"><div class="meta"><div><strong>${o.storeName}</strong> → ${o.customerName}</div><div class="muted">${o.address}</div><div>${o.items.map(i=>`${i.qty}× ${i.name}`).join(', ')}</div><div>Status: <span class="badge">${o.status}</span></div></div><div class="row"><button class="btn" data-dstat="${o.id}|Out for Delivery">Start</button><button class="btn ok" data-dstat="${o.id}|Completed">Delivered</button></div></div>`).join('');
  wrap.querySelectorAll('button[data-dstat]').forEach(b=> b.onclick=()=>{const [id,status]=b.dataset.dstat.split('|'); const orders=load(K.orders,[]); const i=orders.findIndex(x=>x.id===id); if(i>-1){orders[i].status=status; save(K.orders,orders); toast(`Status → ${status}`); renderDriver(); renderOrdersCustomer(); renderAdminOrders()}})}
function refreshProfile(){if(!session) return; $('#pName').textContent=session.name||'—'; $('#pRole').textContent=session.role||'—'; const r=$('.pStoreRow'); if(session.role==='Admin'){r.classList.remove('hidden'); $('#pStore').textContent=session.storeName||'—'} else r.classList.add('hidden'); $('#pPhone').textContent=session.phone||'—'}
function bindNav(){$$('#nav .nav-btn[data-view]').forEach(b=> b.onclick=()=>{const v=b.dataset.view; setActiveNav(v); showView(v); if(v==='home') renderCatalog(); if(v==='cart') renderCart(); if(v==='orders') renderOrdersCustomer(); if(v==='admin'){renderAdminProducts(); renderAdminOrders()} if(v==='driver') renderDriver()}); $('#logoutBtn').onclick=()=>{logout(); toast('Logged out')}}
function bindFilters(){ $('#resetFilters').onclick=()=>{$('#storeFilter').value='All Stores'; $('#catFilter').value='All'; $('#searchInput').value=''; renderCatalog()}; $('#storeFilter').onchange=renderCatalog; $('#catFilter').onchange=renderCatalog; $('#searchInput').oninput=()=>renderCatalog() }
function bindCart(){ $('#placeOrder').onclick=placeOrder }
function bindTabs(){ $$('#admin .tab-btn').forEach(b=> b.onclick=()=>{ $$('#admin .tab-btn').forEach(x=>x.classList.remove('active')); b.classList.add('active'); const tab=b.dataset.tab; $$('#admin .tab').forEach(t=>t.classList.add('hidden')); $(`#${tab}`).classList.remove('hidden'); if(tab==='adminProducts') renderAdminProducts(); if(tab==='adminOrders') renderAdminOrders() }) }
function bindAuth(){ $('#authRole').onchange=()=>{const v=$('#authRole').value; $('#storeRow').classList.toggle('hidden', v!=='Admin')}; $('#authGo').onclick=()=>{const name=$('#authName').value.trim(); const role=$('#authRole').value; const phone=$('#authPhone').value.trim(); const code=$('#authCode').value.trim(); const storeName=role==='Admin'?($('#authStore').value.trim()||'My Headshop'):null; if(!name) return toast('Enter your name');
  const ADMIN_CODE='hippie-admin-2025'; const DRIVER_CODE='hippie-driver-2025'; if(role==='Admin' && code!==ADMIN_CODE) return toast('Admin passcode required'); if(role==='Driver' && code!==DRIVER_CODE) return toast('Driver passcode required');
  const users=load(K.users,[]); let me=users.find(u=>u.name===name && u.role===role && (role!=='Admin' || u.storeName===storeName)); if(!me){me={id:uid(),name,role,phone}; if(role==='Admin') me.storeName=storeName; users.push(me); save(K.users,users)} setSession(me); if(role==='Admin') ensureStoreKnown(storeName);
  $('#auth').classList.add('hidden'); refreshStoreFilters(); renderCatalog(); setActiveNav('home'); showView('home'); toast(`Hi ${name}!`) } }
function init(){initAgeGate(); bindNav(); bindFilters(); bindCart(); bindTabs(); bindAuth(); refreshStoreFilters(); updateCartCount(); if(session){$('#auth').classList.add('hidden'); refreshRoleVisibility(); setActiveNav('home'); showView('home'); renderCatalog()} else {$('#auth').classList.remove('hidden')}}
init();

// ---------- Data Keys ----------

const K = {

  session: 'hh_session',

  products: 'hh_products',

  orders: 'hh_orders',

  users: 'hh_users',   // store known users (created on login for reference)

  stores: 'hh_stores', // known store names

};

// ---------- Seed Data (only if empty) ----------

function seed(){

  const seeded = load(K.products, null);

  if(seeded) return;

  const demoProducts = [

    {id: uid(), storeName:'Happy Hippie HQ', name:'Hemp Flower 3.5g', price:29.99, category:'Flower', desc:'Smooth & legal hemp-derived flower.', inStock:true},

    {id: uid(), storeName:'Happy Hippie HQ', name:'Delta-8 Gummies 500mg', price:39.00, category:'Gummies', desc:'Assorted flavors. 18+ legal hemp.', inStock:true},

    {id: uid(), storeName:'Happy Hippie HQ', name:'510 Vape Cart', price:34.99, category:'Vapes', desc:'Fits standard 510 batteries.', inStock:true},

    {id: uid(), storeName:'Sunrise Headshop', name:'Glass Spoon Pipe', price:19.95, category:'Glass', desc:'Durable, colorful, perfect size.', inStock:true},

    {id: uid(), storeName:'Sunrise Headshop', name:'Grinder (4-piece)', price:24.50, category:'Accessories', desc:'Aluminum teeth, kief catcher.', inStock:true},

  ];

  const demoOrders = [];

  const demoUsers  = [

    {id: uid(), name:'Driver Dan', role:'Driver', phone:'555-2410'},

    {id: uid(), name:'Driver Sky', role:'Driver', phone:'555-7782'},

  ];

  const demoStores = ['Happy Hippie HQ','Sunrise Headshop'];

  save(K.products, demoProducts);

  save(K.orders, demoOrders);

  save(K.users, demoUsers);

  save(K.stores, demoStores);

}

seed();

// ---------- Session / Auth ----------

let session = load(K.session, null);

function setSession(s){

  session = s;

  save(K.session, s);

  refreshRoleVisibility();

  refreshProfile();

}

function logout(){

  localStorage.removeItem(K.session);

  session = null;

  showView('auth');

  $('.admin-only').style.display = 'none';

  $('.driver-only').style.display = 'none';

}

function refreshRoleVisibility(){

  const adminBtns = $$('.admin-only');

  const driverBtns = $$('.driver-only');

  if(!session){

    adminBtns.forEach(b=>b.style.display='none');

    driverBtns.forEach(b=>b.style.display='none');

    return;

  }

  adminBtns.forEach(b=>b.style.display = session.role==='Admin' ? '' : 'none');

  driverBtns.forEach(b=>b.style.display = session.role==='Driver' ? '' : 'none');

}

// ---------- Age Gate ----------

function initAgeGate(){

  const ok = load('hh_age_ok', false);

  if(!ok) $('#ageGate').classList.remove('hidden');

  $('#ageYes').onclick = ()=>{ save('hh_age_ok', true); $('#ageGate').classList.add('hidden'); toast('Welcome!'); };

  $('#ageNo').onclick = ()=>{ toast('18+ required.'); };

}

// ---------- Navigation ----------

function showView(id){

  $$('.view').forEach(v=>v.classList.add('hidden'));

  if(id) $(`#${id}`).classList.remove('hidden');

}

function setActiveNav(viewId){

  $$('#nav .nav-btn').forEach(btn=>{

    btn.classList.toggle('alt', btn.dataset.view===viewId);

  });

}

// ---------- Store Filter Options ----------

function refreshStoreFilters(){

  const stores = load(K.stores, []);

  const storeFilter = $('#storeFilter');

  storeFilter.innerHTML = `<option value="All Stores">All Stores</option>` + stores.map(s=>`<option>${s}</option>`).join('');

}

// ---------- Catalog ----------

function getFilteredProducts(){

  let items = load(K.products, []);

  const storeVal = $('#storeFilter').value || 'All Stores';

  const catVal = $('#catFilter').value || 'All';

  const q = ($('#searchInput').value || '').toLowerCase().trim();

  if(storeVal !== 'All Stores') items = items.filter(p=>p.storeName===storeVal);

  if(catVal !== 'All') items = items.filter(p=>p.category===catVal);

  if(q) items = items.filter(p => [p.name,p.desc,p.category,p.storeName].join(' ').toLowerCase().includes(q));

  return items;

}

function renderCatalog(){

  const grid = $('#catalog');

  const items = getFilteredProducts();

  if(!items.length){

    grid.innerHTML = `<div class="empty">No products match those filters.</div>`;

    return;

  }

  grid.innerHTML = items.map(p=>`

    <div class="card-prod">

      <div class="prod-img">🛍️</div>

      <div class="row" style="justify-content:space-between;">

        <div><strong>${p.name}</strong><br><span class="muted">${p.storeName} • ${p.category}</span></div>

        <div class="price">${fmt(p.price)}</div>

      </div>

      <div class="muted">${p.desc||''}</div>

      <div class="row" style="justify-content:space-between;">

        <span class="badge ${p.inStock?'sec':''}">${p.inStock?'In Stock':'Out of Stock'}</span>

        <button class="btn" data-add="${p.id}" ${p.inStock?'':'disabled'}>Add to Cart</button>

      </div>

    </div>

  `).join('');

  // Hook up Add to Cart

  grid.querySelectorAll('button[data-add]').forEach(btn=>{

    btn.onclick = ()=> addToCart(btn.dataset.add);

  });

}

// ---------- Cart ----------

function getCart(){

  if(!session) return {items:[]};

  const key = `hh_cart_${session.name}`;

  return load(key, {items:[]});

}

function saveCart(cart){

  const key = `hh_cart_${session.name}`;

  save(key, cart);

  updateCartCount();

}

function updateCartCount(){

  const c = getCart();

  const count = c.items.reduce((sum,i)=>sum+i.qty, 0);

  $('#cartCount').textContent = count;

}

function addToCart(productId){

  const products = load(K.products, []);

  const p = products.find(x=>x.id===productId);

  if(!p) return;

  const cart = getCart();

  const sameStore = cart.items.every(i => products.find(x=>x.id===i.productId)?.storeName === p.storeName);

  if(cart.items.length && !sameStore){

    toast('Cart limited to one store at a time. Clear cart to switch stores.');

    return;

  }

  const existing = cart.items.find(i=>i.productId===productId);

  if(existing) existing.qty += 1;

  else cart.items.push({productId: p.id, name:p.name, price:p.price, qty:1, storeName:p.storeName});

  saveCart(cart);

  toast('Added to cart');

}

function renderCart(){

  const wrap = $('#cartList');

  const empty = $('#cartEmpty');

  const cart = getCart();

  if(!cart.items.length){

    wrap.innerHTML = '';

    empty.classList.remove('hidden');

    $('#cartSubtotal').textContent = fmt(0);

    return;

  }

  empty.classList.add('hidden');

  wrap.innerHTML = cart.items.map(i=>`

    <div class="item">

      <div class="meta">

        <div><strong>${i.name}</strong></div>

        <div class="muted">${i.storeName}</div>

        <div>${fmt(i.price)}</div>

      </div>

      <div class="qty">

        <button class="btn" data-dec="${i.productId}">−</button>

        <span>${i.qty}</span>

        <button class="btn" data-inc="${i.productId}">+</button>

        <button class="btn danger" data-rem="${i.productId}">Remove</button>

      </div>

    </div>

  `).join('');

  wrap.querySelectorAll('button[data-inc]').forEach(b=> b.onclick = ()=> changeQty(b.dataset.inc, +1));

  wrap.querySelectorAll('button[data-dec]').forEach(b=> b.onclick = ()=> changeQty(b.dataset.dec, -1));

  wrap.querySelectorAll('button[data-rem]').forEach(b=> b.onclick = ()=> removeFromCart(b.dataset.rem));

  const subtotal = cart.items.reduce((sum,i)=>sum + i.price*i.qty, 0);

  $('#cartSubtotal').textContent = fmt(subtotal);

}

function changeQty(pid, delta){

  const cart = getCart();

  const it = cart.items.find(i=>i.productId===pid);

  if(!it) return;

  it.qty += delta;

  if(it.qty<=0) cart.items = cart.items.filter(i=>i.productId!==pid);

  saveCart(cart);

  renderCart();

}

function removeFromCart(pid){

  const cart = getCart();

  cart.items = cart.items.filter(i=>i.productId!==pid);

  saveCart(cart);

  renderCart();

}

// ---------- Orders ----------

function placeOrder(){

  const cart = getCart();

  if(!session || !cart.items.length) return toast('Cart is empty');

  const addr = $('#checkoutAddress').value.trim();

  if(!addr) return toast('Add a delivery address');

  const pay = $('#payMethod').value;

  const storeName = cart.items[0].storeName;

  const total = cart.items.reduce((s,i)=>s+i.price*i.qty,0);

  const orders = load(K.orders, []);

  orders.push({

    id: uid(),

    storeName,

    customerId: session.id,

    customerName: session.name,

    address: addr,

    payment: pay,

    status: 'Pending',

    items: cart.items.map(i=>({ productId:i.productId, name:i.name, price:i.price, qty:i.qty })),

    total,

    driverId: null,

    createdAt: nowISO()

  });

  save(K.orders, orders);

  // clear cart

  saveCart({items:[]});

  $('#checkoutAddress').value = '';

  updateCartCount();

  toast('Order placed!');

  showView('orders');

  renderOrdersCustomer();

}

function renderOrdersCustomer(){

  const list = $('#orderList');

  const empty = $('#ordersEmpty');

  const orders = load(K.orders, []).filter(o=>o.customerName===session?.name);

  if(!orders.length){

    empty.classList.remove('hidden');

    list.innerHTML = '';

    return;

  }

  empty.classList.add('hidden');

  list.innerHTML = orders.slice().reverse().map(o=>`

    <div class="item">

      <div class="meta">

        <div><strong>${o.storeName}</strong> • ${new Date(o.createdAt).toLocaleString()}</div>

        <div class="muted">${o.items.map(i=>`${i.qty}× ${i.name}`).join(', ')}</div>

        <div><span class="badge">${o.status}</span></div>

      </div>

      <div class="price">${fmt(o.total)}</div>

    </div>

  `).join('');

}

// ---------- Admin ----------

let editingProductId = null;

function ensureStoreKnown(name){

  const stores = load(K.stores, []);

  if(!stores.includes(name)){

    stores.push(name);

    save(K.stores, stores);

    refreshStoreFilters();

  }

}

function renderAdminProducts(){

  const myStore = session?.storeName;

  const items = load(K.products, []).filter(p=>p.storeName===myStore);

  const list = $('#adminProductList');

  if(!items.length){

    list.innerHTML = `<div class="empty">No products yet. Click “New Product”.</div>`;

    return;

  }

  list.innerHTML = items.map(p=>`

    <div class="item">

      <div class="meta">

        <div><strong>${p.name}</strong> • ${p.category}</div>

        <div class="muted">${p.storeName}</div>

        <div>${fmt(p.price)} • ${p.inStock?'In Stock':'Out of Stock'}</div>

      </div>

      <div class="row">

        <button class="btn" data-edit="${p.id}">Edit</button>

        <button class="btn danger" data-del="${p.id}">Delete</button>

      </div>

    </div>

  `).join('');

  list.querySelectorAll('button[data-edit]').forEach(b=> b.onclick = ()=> openProductModal(b.dataset.edit));

  list.querySelectorAll('button[data-del]').forEach(b=> b.onclick = ()=> deleteProduct(b.dataset.del));

}

function openProductModal(id=null){

  editingProductId = id;

  const m = $('#prodModal'); m.classList.remove('hidden');

  $('#prodModalTitle').textContent = id? 'Edit Product' : 'New Product';

  const p = id ? load(K.products, []).find(x=>x.id===id) : null;

  $('#pmName').value = p?.name || '';

  $('#pmPrice').value = p?.price ?? '';

  $('#pmCat').value = p?.category || 'Flower';

  $('#pmDesc').value = p?.desc || '';

  $('#pmStock').value = p?.inStock ? 'true' : 'false';

}

function saveProduct(){

  const name = $('#pmName').value.trim();

  const price = parseFloat($('#pmPrice').value||'0');

  const cat = $('#pmCat').value;

  const desc = $('#pmDesc').value.trim();

  const inStock = $('#pmStock').value==='true';

  if(!name) return toast('Name required');

  const arr = load(K.products, []);

  if(editingProductId){

    const idx = arr.findIndex(x=>x.id===editingProductId);

    if(idx>-1){

      arr[idx] = {...arr[idx], name, price, category:cat, desc, inStock};

    }

  }else{

    arr.push({id:uid(), storeName:session.storeName, name, price, category:cat, desc, inStock});

    ensureStoreKnown(session.storeName);

  }

  save(K.products, arr);

  $('#prodModal').classList.add('hidden');

  renderAdminProducts();

  renderCatalog();

  toast('Saved');

}

function deleteProduct(id){

  const arr = load(K.products, []);

  save(K.products, arr.filter(x=>x.id!==id));

  renderAdminProducts();

  renderCatalog();

  toast('Deleted');

}

$('#pmSave').onclick = saveProduct;

$('#pmCancel').onclick = ()=>{$('#prodModal').classList.add('hidden'); editingProductId=null;};

$('#newProductBtn')?.addEventListener('click', ()=> openProductModal());

// Admin Orders

function renderAdminOrders(){

  const myStore = session?.storeName;

  const orders = load(K.orders, []).filter(o=>o.storeName===myStore).slice().reverse();

  const list = $('#adminOrderList');

  if(!orders.length){ list.innerHTML = `<div class="empty">No orders yet.</div>`; return; }

  const drivers = load(K.users, []).filter(u=>u.role==='Driver');

  list.innerHTML = orders.map(o=>{

    const driverName = o.driverId ? (load(K.users, []).find(u=>u.id===o.driverId)?.name || '—') : '—';

    return `

      <div class="item">

        <div class="meta">

          <div><strong>${o.customerName}</strong> • ${new Date(o.createdAt).toLocaleString()}</div>

          <div class="muted">${o.address}</div>

          <div>${o.items.map(i=>`${i.qty}× ${i.name}`).join(', ')}</div>

          <div>Status: <span class="badge">${o.status}</span></div>

          <div>Driver: <strong>${driverName}</strong></div>

        </div>

        <div class="meta">

          <select class="input small" data-assign="${o.id}">

            <option value="">Assign driver…</option>

            ${drivers.map(d=>`<option value="${d.id}" ${o.driverId===d.id?'selected':''}>${d.name}</option>`).join('')}

          </select>

          <div class="row">

            <button class="btn" data-status="${o.id}|Accepted">Accept</button>

            <button class="btn" data-status="${o.id}|Out for Delivery">Out</button>

            <button class="btn ok" data-status="${o.id}|Completed">Complete</button>

            <button class="btn danger" data-status="${o.id}|Canceled">Cancel</button>

          </div>

          <div class="price" style="text-align:right">${fmt(o.total)}</div>

        </div>

      </div>

    `;

  }).join('');

  // Handlers

  list.querySelectorAll('select[data-assign]').forEach(sel=>{

    sel.onchange = ()=>{

      const id = sel.dataset.assign;

      const val = sel.value || null;

      const orders = load(K.orders, []);

      const idx = orders.findIndex(x=>x.id===id);

      if(idx>-1){ orders[idx].driverId = val; save(K.orders, orders); toast('Driver assigned'); renderAdminOrders(); }

    };

  });

  list.querySelectorAll('button[data-status]').forEach(btn=>{

    btn.onclick = ()=>{

      const [id, status] = btn.dataset.status.split('|');

      const orders = load(K.orders, []);

      const idx = orders.findIndex(x=>x.id===id);

      if(idx>-1){ orders[idx].status = status; save(K.orders, orders); toast(`Status → ${status}`); renderAdminOrders(); renderOrdersCustomer(); renderDriver(); }

    };

  });

}

// Export / Import

$('#exportBtn')?.addEventListener('click', ()=>{

  const blob = {

    products: load(K.products, []),

    orders: load(K.orders, []),

    users: load(K.users, []),

    stores: load(K.stores, [])

  };

  $('#exportArea').value = JSON.stringify(blob, null, 2);

  toast('Export ready');

});

$('#importBtn')?.addEventListener('click', ()=>{

  try{

    const data = JSON.parse($('#importArea').value || '{}');

    if(data.products) save(K.products, data.products);

    if(data.orders) save(K.orders, data.orders);

    if(data.users) save(K.users, data.users);

    if(data.stores) save(K.stores, data.stores);

    toast('Imported');

    // re-render

    refreshStoreFilters(); renderCatalog(); renderOrdersCustomer();

    if(session?.role==='Admin'){ renderAdminProducts(); renderAdminOrders(); }

    if(session?.role==='Driver'){ renderDriver(); }

  }catch(e){ toast('Invalid JSON'); }

});

// ---------- Driver ----------

function renderDriver(){

  const wrap = $('#driverList');

  const empty = $('#driverEmpty');

  if(!session) return;

  const myOrders = load(K.orders, []).filter(o=>o.driverId===session.id).slice().reverse();

  if(!myOrders.length){

    wrap.innerHTML = '';

    empty.classList.remove('hidden');

    return;

  }

  empty.classList.add('hidden');

  wrap.innerHTML = myOrders.map(o=>`

    <div class="item">

      <div class="meta">

        <div><strong>${o.storeName}</strong> → ${o.customerName}</div>

        <div class="muted">${o.address}</div>

        <div>${o.items.map(i=>`${i.qty}× ${i.name}`).join(', ')}</div>

        <div>Status: <span class="badge">${o.status}</span></div>

      </div>

      <div class="row">

        <button class="btn" data-dstat="${o.id}|Out for Delivery">Start</button>

        <button class="btn ok" data-dstat="${o.id}|Completed">Delivered</button>

      </div>

    </div>

  `).join('');

  wrap.querySelectorAll('button[data-dstat]').forEach(b=>{

    b.onclick = ()=>{

      const [id, status] = b.dataset.dstat.split('|');

      const orders = load(K.orders, []);

      const idx = orders.findIndex(x=>x.id===id);

      if(idx>-1){ orders[idx].status=status; save(K.orders, orders); toast(`Status → ${status}`); renderDriver(); renderOrdersCustomer(); renderAdminOrders(); }

    };

  });

}

// ---------- Profile ----------

function refreshProfile(){

  if(!session) return;

  $('#pName').textContent = session.name || '—';

  $('#pRole').textContent = session.role || '—';

  const storeRow = $('.pStoreRow');

  if(session.role==='Admin'){

    storeRow.classList.remove('hidden');

    $('#pStore').textContent = session.storeName || '—';

  } else {

    storeRow.classList.add('hidden');

  }

  $('#pPhone').textContent = session.phone || '—';

}

// ---------- UI Wiring ----------

function bindNav(){

  $$('#nav .nav-btn[data-view]').forEach(btn=>{

    btn.onclick = ()=>{

      const v = btn.dataset.view;

      setActiveNav(v);

      showView(v);

      // on-enter refresh

      if(v==='home'){ renderCatalog(); }

      if(v==='cart'){ renderCart(); }

      if(v==='orders'){ renderOrdersCustomer(); }

      if(v==='admin'){ renderAdminProducts(); renderAdminOrders(); }

      if(v==='driver'){ renderDriver(); }

    };

  });

  $('#logoutBtn').onclick = ()=>{ logout(); toast('Logged out'); };

}

function bindFilters(){

  $('#resetFilters').onclick = ()=>{

    $('#storeFilter').value = 'All Stores';

    $('#catFilter').value = 'All';

    $('#searchInput').value = '';

    renderCatalog();

  };

  $('#storeFilter').onchange = renderCatalog;

  $('#catFilter').onchange = renderCatalog;

  $('#searchInput').oninput = ()=> { renderCatalog(); };

}

function bindCart(){

  $('#placeOrder').onclick = placeOrder;

}

// Tabs (Admin)

function bindTabs(){

  $$('#admin .tab-btn').forEach(btn=>{

    btn.onclick = ()=>{

      $$('#admin .tab-btn').forEach(x=>x.classList.remove('active'));

      btn.classList.add('active');

      const tab = btn.dataset.tab;

      $$('#admin .tab').forEach(t=>t.classList.add('hidden'));

      $(`#${tab}`).classList.remove('hidden');

      if(tab==='adminProducts') renderAdminProducts();

      if(tab==='adminOrders') renderAdminOrders();

    };

  });

}

// Auth

function bindAuth(){

  $('#authRole').onchange = ()=>{

    const v = $('#authRole').value;

    $('#storeRow').classList.toggle('hidden', v!=='Admin');

  };

  $('#authGo').onclick = ()=>{

    const name = $('#authName').value.trim();

    const role = $('#authRole').value;

    const phone = $('#authPhone').value.trim();

    const storeName = role==='Admin' ? ($('#authStore').value.trim() || 'My Headshop') : null;

    if(!name) return toast('Enter your name');

    // Create/remember user

    const users = load(K.users, []);

    let me = users.find(u=>u.name===name && u.role===role && (role!=='Admin' || u.storeName===storeName));

    if(!me){

      me = {id: uid(), name, role, phone};

      if(role==='Admin') me.storeName = storeName;

      users.push(me);

      save(K.users, users);

    }

    setSession(me);

    if(role==='Admin'){ ensureStoreKnown(storeName); }

    // go to appropriate first view

    $('#auth').classList.add('hidden');

    refreshStoreFilters();

    renderCatalog();

    setActiveNav('home');

    showView('home');

    toast(`Hi ${name}!`);

  };

}

// ---------- Init ----------

function init(){

  initAgeGate();

  bindNav();

  bindFilters();

  bindCart();

  bindTabs();

  bindAuth();

  refreshStoreFilters();

  updateCartCount();

  if(session){

    $('#auth').classList.add('hidden');

    refreshRoleVisibility();

    setActiveNav('home');

    showView('home');

    renderCatalog();

  }else{

    $('#auth').classList.remove('hidden');

  }

}

// Start

init();