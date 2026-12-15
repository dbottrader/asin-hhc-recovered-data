// EXTRA stubborn unlock handlers

['pointerdown','mousedown','touchstart','keydown','click','focus'].forEach(ev=>{

  addEventListener(ev, async () => {

    try {

      await ensureAudio();           // call your existing ensureAudio()

      if (typeof overlay!=='undefined' && actx && actx.state === 'running') {

        overlay.style.display = 'none';

      }

    } catch(_) {}

  }, { passive: true, once: false });

});

// Also resume when the tab becomes visible again

document.addEventListener('visibilitychange', async () => {

  if (!document.hidden) {

    try {

      await ensureAudio();

      if (typeof overlay!=='undefined' && actx && actx.state === 'running') {

        overlay.style.display = 'none';

      }

    } catch(_) {}

  }

});