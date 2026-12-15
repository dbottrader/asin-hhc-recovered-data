const whoEl = document.getElementById('who');
const inputEl = document.getElementById('whoInput');
const msgEl = document.getElementById('msg');
const copyBtn = document.getElementById('copyBtn');
const shareBtn = document.getElementById('shareBtn');
const themeBtn = document.getElementById('themeBtn');

const baseMsg = `222 is our reminder we’re aligned and supported. I feel my energy coming back, and it means everything knowing you see it too. We’re on this path together 🙏✨`;

function render(){
  const who = (inputEl.value || 'Mom').trim();
  whoEl.textContent = who;
}

inputEl.addEventListener('input', render);
render();

copyBtn.addEventListener('click', async () => {
  const who = whoEl.textContent;
  const text = `Thanks ${who} ❤️ ${baseMsg}`;
  try{
    await navigator.clipboard.writeText(text);
    copyBtn.textContent = 'Copied ✓';
    setTimeout(()=> copyBtn.textContent = 'Copy', 1200);
  }catch(e){
    alert('Copy failed. Select and copy manually.');
  }
});

shareBtn.addEventListener('click', async () => {
  const who = whoEl.textContent;
  const text = `Thanks ${who} ❤️ ${baseMsg}`;
  if (navigator.share){
    try{
      await navigator.share({ text });
    }catch(e){ /* user cancelled */ }
  }else{
    // Fallback: copy then hint
    try{
      await navigator.clipboard.writeText(text);
      shareBtn.textContent = 'Copied for Share ✓';
      setTimeout(()=> shareBtn.textContent = 'Share', 1200);
    }catch(e){
      alert(text);
    }
  }
});

let light = false;
themeBtn.addEventListener('click', () => {
  light = !light;
  document.documentElement.classList.toggle('light', light);
});