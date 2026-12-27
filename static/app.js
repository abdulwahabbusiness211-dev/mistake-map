(() => {
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const toast = (message, type = 'success') => {
    const node = document.getElementById('toast');
    if (!node) return;
    node.className = 'toast ' + type;
    node.querySelector('.toast-message').textContent = message;
    node.querySelector('.toast-icon').textContent = type === 'error' ? '!' : '✓';
    requestAnimationFrame(() => node.classList.add('show'));
    window.clearTimeout(window.__mistakeToastTimer);
    window.__mistakeToastTimer = window.setTimeout(() => node.classList.remove('show'), 3200);
  };
  window.MistakeMapToast = toast;

  document.addEventListener('DOMContentLoaded', () => {
    const params = new URLSearchParams(location.search);
    if (params.get('submitted') === '1') {
      toast('Your entry is on the map. Thank you.', 'success');
      history.replaceState({}, '', location.pathname);
    }

    const messageSource = document.querySelector('[data-toast-messages]');
    if (messageSource) {
      try {
        const messages = JSON.parse(messageSource.dataset.toastMessages || '[]');
        if (messages.length) {
          const [kind, message] = messages[messages.length - 1];
          toast(message, kind === 'error' ? 'error' : 'success');
        }
      } catch (_) {
        // The server-rendered flash remains available if its enhancement fails.
      }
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
            wrapper.querySelector('.field-error')?.remove();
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
          const wrapper = firstInvalid.closest('.field');
          wrapper?.classList.add('shake');
          window.setTimeout(() => wrapper?.classList.remove('shake'), 450);
          toast('Complete the required fields to continue.', 'error');
          return;
        }

        const button = form.querySelector('button[type="submit"]');
        if (button) {
          button.classList.add('loading');
          button.disabled = true;
          button.querySelector('.btn-label').textContent = 'Adding your entry';
        }
      });

      form.querySelectorAll('input, select, textarea').forEach(field => {
        field.addEventListener('input', () => {
          const wrapper = field.closest('.field');
          wrapper?.classList.remove('invalid');
          wrapper?.querySelector('.field-error')?.remove();
        });
      });
    }

    document.addEventListener('click', event => {
      const link = event.target.closest('a[href]');
      if (!link || event.defaultPrevented || event.metaKey || event.ctrlKey ||
          event.shiftKey || event.altKey || link.target ||
          link.origin !== location.origin || reduced) return;
      const bar = document.getElementById('route-bar');
      if (!bar) return;
      bar.style.opacity = '1';
      bar.style.width = '72%';
      bar.style.transition = 'width .32s ease, opacity .2s';
    });
  });
})();