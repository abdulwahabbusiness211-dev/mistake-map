(() => {
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const ready = () => {
    const header = document.querySelector('.site-header');
    const progress = document.getElementById('scroll-progress');
    const backTop = document.getElementById('back-top');
    let ticking = false;

    const updateScroll = () => {
      const y = window.scrollY;
      const max = document.documentElement.scrollHeight - innerHeight;
      header?.classList.toggle('scrolled', y > 8);
      backTop?.classList.toggle('visible', y > 400);
      if (progress) progress.style.width = (max > 0 ? Math.min(100, y / max * 100) : 0) + '%';
      ticking = false;
    };

    window.addEventListener('scroll', () => {
      if (!ticking) {
        requestAnimationFrame(updateScroll);
        ticking = true;
      }
    }, { passive: true });
    updateScroll();

    backTop?.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
    });

    const counters = [...document.querySelectorAll('[data-count]')];
    const setCounter = node => {
      const target = Math.max(0, Number.parseInt(node.dataset.count || '0', 10) || 0);
      if (reduce || !('IntersectionObserver' in window)) {
        node.textContent = String(target);
        return;
      }
      const started = performance.now();
      const duration = 650;
      const tick = now => {
        const ratio = Math.min(1, (now - started) / duration);
        const eased = 1 - Math.pow(1 - ratio, 3);
        node.textContent = String(Math.round(target * eased));
        if (ratio < 1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    };

    if (counters.length && 'IntersectionObserver' in window && !reduce) {
      const counterObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            setCounter(entry.target);
            observer.unobserve(entry.target);
          }
        });
      }, { threshold: 0.6 });
      counters.forEach(node => counterObserver.observe(node));
    } else {
      counters.forEach(setCounter);
    }

    if (reduce) return;

    const reveal = document.querySelectorAll(
      '.hero-main,.hero-aside,.section-block,.mistake-card,.form-intro,.page-intro,.submission-form,.top-answer-item'
    );

    if ('IntersectionObserver' in window) {
      const revealObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            observer.unobserve(entry.target);
          }
        });
      }, { threshold: 0.12, rootMargin: '0px 0px -35px 0px' });

      reveal.forEach(element => {
        element.classList.add('will-reveal');
        revealObserver.observe(element);
      });
    } else {
      reveal.forEach(element => element.classList.add('is-visible'));
    }

    document.querySelectorAll('.button,.nav-cta').forEach(element => {
      element.addEventListener('pointerdown', () => element.classList.add('is-pressed'));
      ['pointerup', 'pointerleave', 'blur'].forEach(eventName => {
        element.addEventListener(eventName, () => element.classList.remove('is-pressed'));
      });
    });

    const sticky = document.querySelector('.topic-sticky');
    if (sticky && 'IntersectionObserver' in window) {
      const stickyObserver = new IntersectionObserver(([entry]) => {
        sticky.classList.toggle('scrolled', !entry.isIntersecting);
      }, { threshold: 1 });
      stickyObserver.observe(sticky);
    }
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', ready, { once: true });
  } else {
    ready();
  }
})();