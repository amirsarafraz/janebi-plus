document.addEventListener('DOMContentLoaded', () => {
    // ۱. بستن پیام‌های سیستمی (Flash Messages)
    document.querySelectorAll('.alert-close').forEach((btn) => {
        btn.addEventListener('click', () => {
            btn.closest('.alert')?.remove();
        });
    });

    // ۲. سایه ظریف هدر هنگام اسکرول (Sticky Header Shadow)
    const siteHeader = document.querySelector('.site-header');
    if (siteHeader) {
        const toggleHeaderShadow = () => {
            siteHeader.classList.toggle('is-scrolled', window.scrollY > 12);
        };
        window.addEventListener('scroll', toggleHeaderShadow, { passive: true });
        toggleHeaderShadow();
    }

    // ۳. اسلایدر بنرهای تبلیغاتی (در صورت وجود چند بنر)
    const slides = document.querySelectorAll('.hero-slide');
    if (slides.length > 1) {
        let currentIndex = 0;
        const showSlide = (idx) => {
            slides.forEach((s, i) => s.classList.toggle('active', i === idx));
        };

        document.querySelector('.slider-btn.next')?.addEventListener('click', () => {
            currentIndex = (currentIndex + 1) % slides.length;
            showSlide(currentIndex);
        });

        document.querySelector('.slider-btn.prev')?.addEventListener('click', () => {
            currentIndex = (currentIndex - 1 + slides.length) % slides.length;
            showSlide(currentIndex);
        });

        const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        if (!reduceMotion) {
            setInterval(() => {
                currentIndex = (currentIndex + 1) % slides.length;
                showSlide(currentIndex);
            }, 6000);
        }
    }

    // ۴. نمایش/مخفی کردن فیلدهای آدرس و بروزرسانی هزینه بر اساس روش تحویل
    const deliveryRadios = document.querySelectorAll('input[name="delivery_method"]');
    const shippingFields = document.getElementById('shipping-address-fields');
    const pickupNotice = document.getElementById('pickup-notice');
    const deliveryFeeDisplay = document.getElementById('delivery-fee-display');
    const grandTotalDisplay = document.getElementById('grand-total-display');

    const updateDeliveryUI = () => {
        const selected = document.querySelector('input[name="delivery_method"]:checked');
        if (!selected || !shippingFields) return;

        const isPickup = selected.value === 'pickup';
        shippingFields.style.display = isPickup ? 'none' : 'block';
        if (pickupNotice) pickupNotice.style.display = isPickup ? 'block' : 'none';

        if (deliveryFeeDisplay && grandTotalDisplay) {
            const subtotal = Number(grandTotalDisplay.dataset.subtotal || 0);
            const shippingPreview = Number(deliveryFeeDisplay.dataset.shippingFee || 0);
            const fee = isPickup ? 0 : shippingPreview;
            deliveryFeeDisplay.textContent = fee === 0 ? 'رایگان' : `${fee.toLocaleString('fa-IR')} تومان`;
            grandTotalDisplay.textContent = `${(subtotal + fee).toLocaleString('fa-IR')} تومان`;
        }
    };

    if (deliveryRadios.length) {
        deliveryRadios.forEach((r) => r.addEventListener('change', updateDeliveryUI));
        updateDeliveryUI();
    }

    // ۵. افکت Parallax ملایم با حرکت موس روی صحنه ۳بعدی صفحه درباره ما
    const megaScene = document.getElementById('jp-mega-scene');
    if (megaScene && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        megaScene.addEventListener('mousemove', (e) => {
            const rect = megaScene.getBoundingClientRect();
            const x = (e.clientX - rect.left) / rect.width - 0.5;
            const y = (e.clientY - rect.top) / rect.height - 0.5;
            megaScene.style.transform = `rotateY(${x * 12}deg) rotateX(${-y * 12}deg)`;
        });

        megaScene.addEventListener('mouseleave', () => {
            megaScene.style.transform = 'rotateY(0deg) rotateX(0deg)';
        });
    }

    // ۶. منوی همبرگری اکشن‌ها در موبایل
    const menuBtn = document.getElementById('mobile-menu-toggle');
    const mobileActions = document.getElementById('mobile-actions-panel');

    if (menuBtn && mobileActions) {
        menuBtn.addEventListener('click', () => {
            const isOpen = mobileActions.classList.toggle('is-open');
            menuBtn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
            menuBtn.textContent = isOpen ? '✕' : '☰';
        });

        mobileActions.querySelectorAll('a').forEach((link) => {
            link.addEventListener('click', () => {
                mobileActions.classList.remove('is-open');
                menuBtn.setAttribute('aria-expanded', 'false');
                menuBtn.textContent = '☰';
            });
        });
    }

    // ۷. دکمه تغییر تم روشن/تیره
    const toggleBtn = document.getElementById('theme-toggle');
    const root = document.documentElement;

    const updateThemeButton = () => {
        if (!toggleBtn) return;
        const isDark = root.getAttribute('data-theme') === 'dark';
        const iconEl = toggleBtn.querySelector('.theme-icon');
        const labelEl = toggleBtn.querySelector('.theme-label');
        if (iconEl) iconEl.textContent = isDark ? '☀️' : '🌙';
        if (labelEl) labelEl.textContent = isDark ? 'روشن' : 'تیره';
    };

    updateThemeButton();

    if (toggleBtn) {
        toggleBtn.addEventListener('click', () => {
            const isDark = root.getAttribute('data-theme') === 'dark';
            if (isDark) {
                root.removeAttribute('data-theme');
                localStorage.setItem('jp-theme', 'light');
            } else {
                root.setAttribute('data-theme', 'dark');
                localStorage.setItem('jp-theme', 'dark');
            }
            updateThemeButton();
        });
    }
});