// Sample demo products (normally from a database)
const products = [
{ id: 1, name: "Blue Dream 1g", price: 12.99, img: "https://picsum.photos/seed/hippie1/150" },
{ id: 2, name: "Gummy Bears 100mg", price: 15.99, img: "https://picsum.photos/seed/hippie2/150" },
{ id: 3, name: "Glass Spoon Pipe", price: 18.99, img: "https://picsum.photos/seed/hippie3/150" }
];


const cart = [];


// Render products
document.getElementById("products").innerHTML = products.map(p => `
<div class="product">
<img src="${p.img}" alt="${p.name}" style="width:100%; border-radius:8px;"/>
<h3>${p.name}</h3>
<p>$${p.price.toFixed(2)}</p>
<button onclick="addToCart(${p.id})">Add to Cart</button>
</div>
`).join("");


function addToCart(id){
const product = products.find(p => p.id === id);
cart.push(product);
renderCart();
}


function renderCart(){
const list = document.getElementById("cart");
list.innerHTML = cart.map((item,i)=> `<li>${item.name} – $${item.price.toFixed(2)} <button onclick="removeFromCart(${i})">x</button></li>`).join("");
}


function removeFromCart(index){
cart.splice(index,1);
renderCart();
}


// Checkout demo
document.getElementById("checkout").addEventListener("click", ()=>{
if(cart.length === 0){
alert("Cart is empty!");
return;
}
const total = cart.reduce((sum,item)=> sum + item.price, 0);
alert(`Order placed! Total: $${total.toFixed(2)}`);
cart.length = 0;
renderCart();
});