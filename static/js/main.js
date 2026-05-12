/* Rocky Point Raiders MC - main JS */
(function () {
    'use strict';

    // ---------- Navbar scroll effect ----------
    const navbar = document.querySelector('.navbar');
    const onScroll = () => {
        if (!navbar) return;
        if (window.scrollY > 30) navbar.classList.add('scrolled');
        else navbar.classList.remove('scrolled');
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();

    // ---------- Mobile nav toggle ----------
    const toggle = document.querySelector('.nav-toggle');
    const navLinks = document.querySelector('.nav-links');
    if (toggle && navLinks) {
        toggle.addEventListener('click', () => {
            navLinks.classList.toggle('open');
        });
    }

    // ---------- Auto-dismiss alerts ----------
    document.querySelectorAll('.alert').forEach(a => {
        setTimeout(() => {
            a.style.transition = 'opacity .4s, transform .4s';
            a.style.opacity = '0';
            a.style.transform = 'translateX(40px)';
            setTimeout(() => a.remove(), 400);
        }, 5000);
    });

    // ---------- Counter animation ----------
    const counters = document.querySelectorAll('[data-count]');
    if (counters.length && 'IntersectionObserver' in window) {
        const animate = (el) => {
            const target = parseInt(el.dataset.count, 10);
            const duration = 1600;
            const start = performance.now();
            const step = (t) => {
                const progress = Math.min((t - start) / duration, 1);
                const ease = 1 - Math.pow(1 - progress, 3);
                el.textContent = Math.floor(ease * target).toLocaleString();
                if (progress < 1) requestAnimationFrame(step);
                else el.textContent = target.toLocaleString();
            };
            requestAnimationFrame(step);
        };
        const obs = new IntersectionObserver((entries) => {
            entries.forEach(e => {
                if (e.isIntersecting) {
                    animate(e.target);
                    obs.unobserve(e.target);
                }
            });
        }, { threshold: 0.4 });
        counters.forEach(c => obs.observe(c));
    }

    // ---------- Reveal on scroll ----------
    if ('IntersectionObserver' in window) {
        const reveals = document.querySelectorAll('.reveal');
        const obs = new IntersectionObserver((entries) => {
            entries.forEach(e => {
                if (e.isIntersecting) {
                    e.target.classList.add('is-visible');
                    obs.unobserve(e.target);
                }
            });
        }, { threshold: 0.15 });
        reveals.forEach(r => obs.observe(r));
    }
})();
