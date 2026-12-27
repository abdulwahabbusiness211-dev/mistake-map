(() => {
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const toast = (message, type='success') => {
    const node = document.getElementById('toast');
    if (!node) return;
    node.className = 'toast ' + type;
    node.querySelector('.toast-message').textContent = message;
    node.querySelector('.toast-icon').textContent = type === 'error' ? '!' : '✓';
    requestAnimationFrame(() => node.classList.add('show'));
    window.clearTimeout(window.__mistakeToastTimer);
    window.__mistakeToastTimer = window.setTimeout(() => node.classList.remove('show'), 3000);
  };
  window.MistakeMapToast = toast;

  document.addEventListener('DOMContentLoaded', () => {
    const params = new URLSearchParams(location.search);
    if (params.get('submitted') === '1') {
      toast('Mistake added. Thank you.', 'success');
      if (!reduced) burstConfetti();
      history.replaceState({}, '', location.pathname);
    }
    const messageSource = document.querySelector('[data-toast-messages]');
    if (messageSource) {
      try {
        const messages = JSON.parse(messageSource.dataset.toastMessages || '[]');
        if (messages.length) toast(messages[messages.length - 1][1], messages[messages.length - 1][0] === 'error' ? 'error' : 'success');
      } catch (_) { /* Ignore malformed flash payloads; page content remains available. */ }
    }
    const form = document.querySelector('.submission-form');
    if (form) {
      form.addEventListener('submit', event => {
        let firstInvalid = null;
        form.querySelectorAll('[required]').forEach(field => {
          const wrapper = field.closest('.field');
          const invalid = !field.value.trim();
          if (wrapper) {
            wrapper.classList.toggle('invalid', invalid);
            const old = wrapper.querySelector('.field-error');
            if (old) old.remove();
            if (invalid) {
              const error = document.createElement('p');
              error.className = 'field-error';
              error.textContent = 'This field is required.';
              wrapper.append(error);
            }
          }
          if (invalid && !firstInvalid) firstInvalid = field;
        });
        if (firstInvalid) {
          event.preventDefault();
          firstInvalid.focus();
          firstInvalid.closest('.field')?.classList.add('shake');
          window.setTimeout(() => firstInvalid.closest('.field')?.classList.remove('shake'), 450);
          toast('Please complete the required fields.', 'error');
          return;
        }
        const button = form.querySelector('button[type="submit"]');
        if (button) {
          button.classList.add('loading');
          button.disabled = true;
          button.innerHTML = '<span class="btn-label">Sharing anonymously</span><span class="btn-spinner" aria-hidden="true"></span>';
        }
      });
      form.querySelectorAll('input,select,textarea').forEach(field => {
        field.addEventListener('input', () => field.closest('.field')?.classList.remove('invalid'));
      });
    }
    const backTop = document.getElementById('back-top');
    const updateScroll = () => {
      const y = window.scrollY || 0;
      backTop?.classList.toggle('visible', y > 400);
      const max = document.documentElement.scrollHeight - innerHeight;
      const progress = max > 0 ? Math.min(100, y / max * 100) : 0;
      const bar = document.getElementById('scroll-progress');
      if (bar) bar.style.width = progress + '%';
    };
    window.addEventListener('scroll', updateScroll, {passive:true});
    updateScroll();
    backTop?.addEventListener('click', () => window.scrollTo({top:0,behavior:reduced?'auto':'smooth'}));

    document.addEventListener('click', event => {
      const link = event.target.closest('a[href]');
      if (!link || event.defaultPrevented || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || link.target || link.origin !== location.origin) return;
      const bar = document.getElementById('route-bar');
      if (!bar || reduced) return;
      bar.style.opacity = '1';
      bar.style.width = '70%';
      bar.style.transition = 'width .35s ease, opacity .2s';
    });
  });

  function burstConfetti() {
    const colors = ['#7c6cff','#ff4d5e','#3ddc84','#b8b0ff'];
    for (let i=0;i<24;i++) {
      const dot = document.createElement('i');
      const angle = Math.random()*Math.PI*2;
      const distance = 80 + Math.random()*320;
      dot.style.cssText = 'position:fixed;z-index:120;left:50%;top:45%;width:5px;height:5px;border-radius:50%;pointer-events:none;background:'+colors[i%colors.length];
      document.body.append(dot);
      const x = Math.cos(angle)*distance, y = Math.sin(angle)*distance;
      if (window.gsap) gsap.to(dot,{x,y,opacity:0,scale:0,duration:1.2+Math.random()*.5,ease:'power2.out',onComplete:()=>dot.remove()});
      else { dot.animate([{transform:'translate(0,0)',opacity:1},{transform:'translate('+x+'px,'+y+'px)',opacity:0}],{duration:1300, easing:'ease-out'}).onfinish=()=>dot.remove(); }
    }
  }
})();