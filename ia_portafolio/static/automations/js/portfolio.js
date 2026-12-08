/* Portfolio - JavaScript interactivo con tema oscuro */
/* IntersectionObserver, menú hamburguesa, explorador de carpetas, lightbox y formulario */

document.addEventListener('DOMContentLoaded', function () {
    initObserver();
    initMobileMenu();
    initSmoothLinks();
    initProjectFolders();
    initLightbox();
    initContactForm();
    initHeaderScroll();
    initToastAutoHide();
});

function initObserver() {
    const animatedElements = document.querySelectorAll('[data-animate]');
    if (animatedElements.length === 0) return;

    const observer = new IntersectionObserver(
        (entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('visible');
                }
            });
        },
        {
            threshold: 0.08,
            rootMargin: '0px 0px -30px 0px',
        }
    );

    animatedElements.forEach((el) => observer.observe(el));
}

function initMobileMenu() {
    const hamburger = document.querySelector('.hamburger');
    const navLinks = document.querySelector('.nav-links');
    if (!hamburger || !navLinks) return;

    const resetBars = () => {
        hamburger.setAttribute('aria-expanded', 'false');
        hamburger.querySelectorAll('span').forEach((span) => {
            span.style.transform = 'none';
            span.style.opacity = '1';
        });
    };

    hamburger.addEventListener('click', function () {
        const isOpen = navLinks.classList.toggle('active');
        hamburger.setAttribute('aria-expanded', isOpen ? 'true' : 'false');

        const spans = this.querySelectorAll('span');
        if (isOpen && spans.length === 3) {
            spans[0].style.transform = 'rotate(45deg) translate(5px, 5px)';
            spans[1].style.opacity = '0';
            spans[2].style.transform = 'rotate(-45deg) translate(5px, -5px)';
        } else {
            resetBars();
        }
    });

    navLinks.querySelectorAll('a').forEach((link) => {
        link.addEventListener('click', () => {
            navLinks.classList.remove('active');
            resetBars();
        });
    });
}

function initSmoothLinks() {
    document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
        anchor.addEventListener('click', function (e) {
            const href = this.getAttribute('href');
            if (!href || href === '#') return;
            const target = document.querySelector(href);
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });
}

function initProjectFolders() {
    const folderCards = document.querySelectorAll('.folder-card[data-folder-target]');
    const panels = document.querySelectorAll('.folder-explorer-panel');
    if (folderCards.length === 0 || panels.length === 0) return;

    const openPanel = (panelId, shouldScroll = true) => {
        panels.forEach((panel) => {
            const match = panel.id === panelId;
            panel.classList.toggle('is-open', match);
            panel.setAttribute('aria-hidden', match ? 'false' : 'true');
        });

        folderCards.forEach((card) => {
            card.classList.toggle('is-active', card.dataset.folderTarget === panelId);
        });

        if (shouldScroll) {
            const activePanel = document.getElementById(panelId);
            if (activePanel) {
                activePanel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            }
        }
    };

    folderCards.forEach((card) => {
        card.addEventListener('click', function (e) {
            if (e.target.closest('a')) return;
            openPanel(this.dataset.folderTarget, true);
        });
    });

    document.querySelectorAll('[data-folder-open]').forEach((btn) => {
        btn.addEventListener('click', function (e) {
            e.stopPropagation();
            openPanel(this.dataset.folderOpen, true);
        });
    });

    document.querySelectorAll('[data-folder-close]').forEach((btn) => {
        btn.addEventListener('click', function () {
            const panel = document.getElementById(this.dataset.folderClose);
            if (panel) {
                panel.classList.remove('is-open');
                panel.setAttribute('aria-hidden', 'true');
            }
            folderCards.forEach((card) => card.classList.remove('is-active'));
        });
    });
}

function initLightbox() {
    const modal = document.getElementById('capture-lightbox');
    if (!modal) return;

    const imgEl = document.getElementById('lightbox-img');
    const titleEl = document.getElementById('lightbox-title');
    const descEl = document.getElementById('lightbox-desc');
    const counterEl = document.getElementById('lightbox-counter');
    const prevBtn = modal.querySelector('.lightbox-prev');
    const nextBtn = modal.querySelector('.lightbox-next');

    let currentGroup = [];
    let currentIndex = 0;

    const renderSlide = () => {
        const item = currentGroup[currentIndex];
        if (!item) return;
        imgEl.src = item.dataset.lightboxSrc;
        imgEl.alt = item.dataset.lightboxTitle || '';
        titleEl.textContent = item.dataset.lightboxTitle || '';
        descEl.textContent = item.dataset.lightboxDesc || '';
        counterEl.textContent = `${currentIndex + 1} / ${currentGroup.length}`;
    };

    const closeModal = () => {
        modal.classList.remove('is-open');
        modal.setAttribute('aria-hidden', 'true');
        document.body.style.overflow = '';
    };

    document.querySelectorAll('.capture-card[data-lightbox-src]').forEach((card) => {
        card.addEventListener('click', function () {
            const groupName = this.dataset.lightboxGroup;
            currentGroup = Array.from(
                document.querySelectorAll(`.capture-card[data-lightbox-group="${groupName}"]`)
            );
            currentIndex = currentGroup.indexOf(this);
            renderSlide();
            modal.classList.add('is-open');
            modal.setAttribute('aria-hidden', 'false');
            document.body.style.overflow = 'hidden';
        });
    });

    modal.querySelectorAll('[data-lightbox-close]').forEach((el) => {
        el.addEventListener('click', closeModal);
    });

    if (prevBtn) {
        prevBtn.addEventListener('click', () => {
            if (currentGroup.length === 0) return;
            currentIndex = (currentIndex - 1 + currentGroup.length) % currentGroup.length;
            renderSlide();
        });
    }

    if (nextBtn) {
        nextBtn.addEventListener('click', () => {
            if (currentGroup.length === 0) return;
            currentIndex = (currentIndex + 1) % currentGroup.length;
            renderSlide();
        });
    }

    document.addEventListener('keydown', (e) => {
        if (!modal.classList.contains('is-open')) return;
        if (e.key === 'Escape') closeModal();
        if (e.key === 'ArrowLeft' && prevBtn) prevBtn.click();
        if (e.key === 'ArrowRight' && nextBtn) nextBtn.click();
    });
}

function initContactForm() {
    const form = document.querySelector('.contact-form form');
    if (!form) return;

    const botonSubmit = form.querySelector('button[type="submit"]');

    form.addEventListener('submit', function (e) {
        let valido = true;

        const nombre = form.querySelector('input[name="nombre"]');
        const correo = form.querySelector('input[name="correo"]');
        const asunto = form.querySelector('input[name="asunto"]');
        const mensajeInput = form.querySelector('textarea[name="mensaje"]');

        form.querySelectorAll('.error').forEach((el) => el.remove());
        [nombre, correo, asunto, mensajeInput].forEach((input) => {
            if (input) input.style.borderColor = '';
        });

        if (!nombre || !nombre.value.trim()) {
            crearError(nombre, 'Por favor ingresa tu nombre');
            valido = false;
        }

        if (!correo || !correo.value.trim()) {
            crearError(correo, 'Por favor ingresa tu correo');
            valido = false;
        } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(correo.value)) {
            crearError(correo, 'Por favor ingresa un correo válido');
            valido = false;
        }

        if (!asunto || !asunto.value.trim()) {
            crearError(asunto, 'Por favor ingresa un asunto');
            valido = false;
        }

        if (!mensajeInput || !mensajeInput.value.trim()) {
            crearError(mensajeInput, 'Por favor ingresa un mensaje');
            valido = false;
        }

        if (!valido) {
            e.preventDefault();
            return;
        }

        if (botonSubmit) {
            botonSubmit.disabled = true;
            botonSubmit.textContent = 'Enviando...';
        }
    });
}

function crearError(input, mensaje) {
    if (!input) return;
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error';
    errorDiv.style.color = '#ff6b35';
    errorDiv.style.fontSize = '0.8rem';
    errorDiv.style.marginTop = '0.25rem';
    errorDiv.textContent = mensaje;

    input.parentElement.appendChild(errorDiv);
    input.style.borderColor = '#ff6b35';
}

function initHeaderScroll() {
    const header = document.querySelector('header');
    if (!header) return;

    let lastScroll = 0;
    window.addEventListener('scroll', () => {
        const currentScroll = window.pageYOffset;
        if (currentScroll > lastScroll && currentScroll > 120) {
            header.style.transform = 'translateY(-100%)';
        } else {
            header.style.transform = 'translateY(0)';
        }
        lastScroll = currentScroll;
    });
}

function initToastAutoHide() {
    const toasts = document.querySelectorAll('.alert-toast');
    toasts.forEach((toast) => {
        setTimeout(() => {
            toast.style.transition = 'opacity 0.4s ease';
            toast.style.opacity = '0';
            setTimeout(() => {
                toast.style.display = 'none';
            }, 400);
        }, 5000);
    });
}
