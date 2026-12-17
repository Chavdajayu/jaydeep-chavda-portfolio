/* Jaydeepsinh Chavda portfolio — small, progressive enhancements. */
(() => {
  'use strict';

  const root = document.documentElement;
  root.classList.add('js');

  const qs = (sel, ctx = document) => ctx.querySelector(sel);
  const qsa = (sel, ctx = document) => Array.from(ctx.querySelectorAll(sel));

  /* ---------- Header scroll + mobile menu ---------- */
  const header = qs('[data-header]');
  const menuBtn = qs('[data-menu-toggle]');
  const mobileMenu = qs('[data-mobile-menu]');

  const setMenu = (open) => {
    if (!mobileMenu || !menuBtn) return;
    mobileMenu.hidden = !open;
    menuBtn.setAttribute('aria-expanded', String(open));
    document.body.classList.toggle('menu-open', open);
    if (open) {
      const first = mobileMenu.querySelector('a, button');
      if (first) first.focus();
    } else {
      menuBtn.focus();
    }
  };

  if (menuBtn) {
    menuBtn.addEventListener('click', () => setMenu(mobileMenu.hidden));
  }

  if (mobileMenu) {
    mobileMenu.addEventListener('click', (e) => {
      if (e.target instanceof Element && e.target.closest('a')) setMenu(false);
    });
  }

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && mobileMenu && !mobileMenu.hidden) {
      setMenu(false);
    }
  });

  let scrollTicking = false;
  const onScroll = () => {
    if (scrollTicking) return;
    scrollTicking = true;
    requestAnimationFrame(() => {
      if (header) header.classList.toggle('is-scrolled', window.scrollY > 12);
      scrollTicking = false;
    });
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---------- Reveal ---------- */
  const revealEls = qsa('.reveal');
  if ('IntersectionObserver' in window && revealEls.length) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-in');
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.12 });
    revealEls.forEach((el) => io.observe(el));
    window.setTimeout(() => revealEls.forEach((el) => el.classList.add('is-in')), 2600);
  } else {
    revealEls.forEach((el) => el.classList.add('is-in'));
  }

  /* ---------- Work filter ---------- */
  const filterBar = qs('[data-filter-bar]');
  if (filterBar) {
    const buttons = qsa('[data-filter]', filterBar);
    const items = qsa('[data-work-item]');
    const count = qs('[data-work-count]');
    const apply = (value) => {
      let visible = 0;
      items.forEach((item) => {
        const match = value === 'all' || item.dataset.category === value;
        item.hidden = !match;
        if (match) visible += 1;
      });
      if (count) count.textContent = String(visible);
      buttons.forEach((btn) => btn.classList.toggle('is-active', btn.dataset.filter === value));
    };
    buttons.forEach((btn) => {
      btn.addEventListener('click', () => apply(btn.dataset.filter || 'all'));
    });
    apply('all');
  }

  /* ---------- Contact form ---------- */
  const form = qs('[data-contact-form]');
  if (form) {
    const note = qs('[data-form-note]', form.parentElement || document);
    const success = qs('[data-form-success]', form.parentElement || document);
    const submitBtn = qs('button[type="submit"]', form);

    const setFieldError = (name, message) => {
      const field = form.querySelector(`[data-field="${name}"]`);
      if (!field) return;
      field.classList.toggle('invalid', Boolean(message));
      const err = field.querySelector('.err');
      if (err) err.textContent = message || '';
    };

    const clearErrors = () => {
      qsa('[data-field]', form).forEach((field) => {
        field.classList.remove('invalid');
        const err = field.querySelector('.err');
        if (err) err.textContent = '';
      });
      if (note) note.textContent = '';
    };

    const clientValidate = (payload) => {
      const errors = {};
      if (payload.name.trim().length < 2) errors.name = 'Please enter your name.';
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(payload.email)) errors.email = 'Please enter a valid email address.';
      if (payload.company.trim().length < 2) errors.company = 'Please enter your company or project name.';
      if (!['Website', 'Web app', 'Full-stack', 'WordPress / Shopify', 'Other'].includes(payload.projectType)) errors.projectType = 'Please choose a project type.';
      if (payload.message.trim().length < 30) errors.message = 'Please write at least 30 characters.';
      if (!payload.consent) errors.consent = 'Please accept the privacy policy.';
      return errors;
    };

    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      clearErrors();

      const data = new FormData(form);
      const payload = {
        name: String(data.get('name') || ''),
        email: String(data.get('email') || ''),
        company: String(data.get('company') || ''),
        projectType: String(data.get('projectType') || ''),
        message: String(data.get('message') || ''),
        contactPref: data.get('contactPref') === 'WhatsApp' ? 'WhatsApp' : 'Email',
        consent: data.get('consent') === 'on',
        locale: 'en',
        page: window.location.pathname,
        website: String(data.get('website') || ''),
      };

      const errors = clientValidate(payload);
      if (Object.keys(errors).length) {
        Object.entries(errors).forEach(([name, message]) => setFieldError(name, message));
        if (note) note.textContent = 'Please fix the highlighted fields.';
        return;
      }

      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.dataset.label = submitBtn.textContent;
        submitBtn.textContent = 'Sending…';
      }

      try {
        const response = await fetch('/api/contact/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
        const result = await response.json().catch(() => ({}));
        if (!response.ok || !result.ok) {
          const serverErrors = result.errors || {};
          if (Object.keys(serverErrors).length) {
            Object.entries(serverErrors).forEach(([name, message]) => setFieldError(name, message));
            if (note) note.textContent = 'Please fix the highlighted fields.';
          } else {
            if (note) note.textContent = result.error || 'Something went wrong. Please try again.';
          }
          return;
        }
        form.hidden = true;
        if (success) success.hidden = false;
        if (note) note.textContent = '';
      } catch {
        if (note) note.textContent = 'Network error. Please try again.';
      } finally {
        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.textContent = submitBtn.dataset.label || 'Send message';
        }
      }
    });
  }

  /* ---------- Chat widget ---------- */
  const chat = qs('[data-chat]');
  if (chat) {
    const panel = qs('[data-chat-panel]', chat);
    const toggle = qs('[data-chat-toggle]', chat);
    const log = qs('[data-chat-log]', chat);
    const form = qs('[data-chat-form]', chat);
    const chips = qsa('[data-chat-reply]', chat);

    const answers = {
      work: 'I build responsive websites and web apps. Recent projects include Medi-Payment Reminder, SSEMS, VisitSafe, and ActionVerse. Open the Work page to read about each one.',
      stack: 'My main stack is HTML5, CSS3, JavaScript, React, Tailwind CSS, Python, Flask, Node.js, Firebase, and MySQL. I also work with WordPress and Shopify.',
      availability: 'I currently work full-time as a Frontend Developer at TechForbs. I am open to freelance work and full-time roles. Send a message through the contact form with the details.',
      contact: 'You can email chavdajaydeep128@gmail.com, call +91 70465 35767, or open https://wa.me/917046535767 for WhatsApp. The contact page has a form too.',
      services: 'I offer project planning, UI/UX, frontend development, full-stack web apps, WordPress and Shopify work, testing and QA, data and automation, and deployment support.',
    };

    const reply = (text) => {
      if (!log) return;
      const msg = document.createElement('p');
      msg.className = 'chat-msg bot';
      msg.textContent = text;
      log.appendChild(msg);
      log.scrollTop = log.scrollHeight;
    };

    const userMsg = (text) => {
      if (!log) return;
      const msg = document.createElement('p');
      msg.className = 'chat-msg user';
      msg.textContent = text;
      log.appendChild(msg);
      log.scrollTop = log.scrollHeight;
    };

    const setOpen = (open) => {
      chat.classList.toggle('is-open', open);
      if (toggle) toggle.setAttribute('aria-expanded', String(open));
      if (panel) panel.hidden = !open;
      if (open && panel) {
        const input = panel.querySelector('input');
        if (input) input.focus();
      }
    };

    if (toggle) {
      toggle.addEventListener('click', () => setOpen(!chat.classList.contains('is-open')));
    }

    qsa('[data-chat-close]', chat).forEach((btn) => {
      btn.addEventListener('click', () => setOpen(false));
    });

    chips.forEach((chip) => {
      chip.addEventListener('click', () => {
        const key = chip.dataset.chatReply;
        userMsg(chip.textContent || '');
        window.setTimeout(() => reply(answers[key] || 'Send me a message through the contact form and I will get back to you.'), 180);
      });
    });

    if (form) {
      form.addEventListener('submit', (event) => {
        event.preventDefault();
        const input = form.querySelector('input');
        const text = input ? input.value.trim() : '';
        if (!text) return;
        userMsg(text);
        if (input) input.value = '';
        const lower = text.toLowerCase();
        let key = null;
        if (/(project|work|portfolio)/.test(lower)) key = 'work';
        else if (/(stack|tech|tools?|language|framework)/.test(lower)) key = 'stack';
        else if (/(available|hire|freelance|role|job)/.test(lower)) key = 'availability';
        else if (/(contact|email|phone|whatsapp|reach)/.test(lower)) key = 'contact';
        else if (/(service|offer|help)/.test(lower)) key = 'services';
        window.setTimeout(() => {
          if (key) reply(answers[key]);
          else reply('Good question. The best way to reach me is through the contact form or by email at chavdajaydeep128@gmail.com. I will reply as soon as I can.');
        }, 180);
      });
    }
  }

  /* ---------- Year ---------- */
  qsa('[data-year]').forEach((el) => {
    el.textContent = String(new Date().getFullYear());
  });

  /* ---------- External link safety ---------- */
  qsa('a[target="_blank"]').forEach((a) => {
    if (!a.rel) a.rel = 'noopener noreferrer';
  });
})();
