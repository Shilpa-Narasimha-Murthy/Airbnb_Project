/* =============================================
   MAIN JS — Airbnb Clone
   ============================================= */

// ---------- Navbar scroll effect ----------
const navbar = document.getElementById('navbar');
window.addEventListener('scroll', () => {
  if (window.scrollY > 20) {
    navbar.classList.add('scrolled');
  } else {
    navbar.classList.remove('scrolled');
  }
});

// ---------- Flash message auto-dismiss ----------
document.addEventListener('DOMContentLoaded', () => {
  const flashes = document.querySelectorAll('.flash-msg');
  flashes.forEach((msg, i) => {
    setTimeout(() => {
      msg.style.transition = 'all 0.4s ease';
      msg.style.transform = 'translateX(120%)';
      msg.style.opacity = '0';
      setTimeout(() => msg.remove(), 400);
    }, 4000 + i * 500);
  });
});

// ---------- User dropdown menu ----------
function toggleUserMenu(event) {
  event.stopPropagation();
  const dropdown = document.getElementById('userDropdown');
  if (dropdown) dropdown.classList.toggle('show');
}

document.addEventListener('click', () => {
  const dropdown = document.getElementById('userDropdown');
  if (dropdown) dropdown.classList.remove('show');
});

// ---------- Mobile menu toggle ----------
function toggleMobileMenu() {
  const dropdown = document.getElementById('userDropdown');
  if (dropdown) {
    dropdown.classList.toggle('show');
    // Ensure it's visible for mobile
    dropdown.style.position = 'fixed';
    dropdown.style.top = '70px';
    dropdown.style.right = '16px';
    dropdown.style.left = '16px';
    dropdown.style.minWidth = 'auto';
  }
}

// ---------- Wishlist toggle (AJAX) ----------
async function toggleWishlist(event, propertyId, btn) {
  event.stopPropagation();
  event.preventDefault();
  try {
    const response = await fetch(`/wishlist/toggle/${propertyId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' }
    });
    const data = await response.json();
    const icon = btn.querySelector('i');
    if (data.status === 'added') {
      btn.classList.add('active');
      icon.className = 'fas fa-heart';
      showToast('Saved to wishlist ❤️', 'success');
    } else {
      btn.classList.remove('active');
      icon.className = 'far fa-heart';
      showToast('Removed from wishlist', 'info');
      // If we're on wishlist page, remove card
      const card = btn.closest('.property-card');
      if (card && window.location.pathname.includes('/wishlist')) {
        card.style.transition = 'all 0.3s ease';
        card.style.transform = 'scale(0.95)';
        card.style.opacity = '0';
        setTimeout(() => card.remove(), 300);
      }
    }
  } catch (e) {
    showToast('Please log in to save listings.', 'warning');
  }
}

// ---------- Show toast notification ----------
function showToast(message, type = 'info') {
  const container = document.getElementById('flashContainer') || createFlashContainer();
  const icons = {
    success: 'fa-check-circle',
    danger: 'fa-times-circle',
    warning: 'fa-exclamation-circle',
    info: 'fa-info-circle'
  };
  const toast = document.createElement('div');
  toast.className = `flash-msg ${type}`;
  toast.innerHTML = `
    <i class="fas ${icons[type] || icons.info}"></i>
    <span>${message}</span>
    <button class="flash-close" onclick="this.parentElement.remove()">×</button>
  `;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.transition = 'all 0.4s ease';
    toast.style.transform = 'translateX(120%)';
    toast.style.opacity = '0';
    setTimeout(() => toast.remove(), 400);
  }, 3500);
}

function createFlashContainer() {
  const div = document.createElement('div');
  div.id = 'flashContainer';
  div.className = 'flash-container';
  document.body.appendChild(div);
  return div;
}

// ---------- Smooth scroll anchor links ----------
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', e => {
    const target = document.querySelector(a.getAttribute('href'));
    if (target) {
      e.preventDefault();
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  });
});

// ---------- Active category pill highlight ----------
const currentUrl = window.location.href;
document.querySelectorAll('.category-pill').forEach(pill => {
  if (pill.href && currentUrl === pill.href) {
    pill.classList.add('active');
  }
});

// ---------- Categories scroll controls ----------
function scrollCategories(direction) {
  const strip = document.getElementById('categoriesStrip');
  if (!strip) return;
  
  const scrollAmount = 300;
  const targetScroll = strip.scrollLeft + (direction * scrollAmount);
  
  strip.scrollTo({
    left: targetScroll,
    behavior: 'smooth'
  });
  
  // Update button states
  setTimeout(updateScrollButtons, 300);
}

function updateScrollButtons() {
  const strip = document.getElementById('categoriesStrip');
  const leftBtn = document.querySelector('.categories-scroll-left');
  const rightBtn = document.querySelector('.categories-scroll-right');
  
  if (!strip || !leftBtn || !rightBtn) return;
  
  leftBtn.disabled = strip.scrollLeft <= 0;
  rightBtn.disabled = strip.scrollLeft >= (strip.scrollWidth - strip.clientWidth - 10);
}

// Initialize scroll buttons on page load
document.addEventListener('DOMContentLoaded', updateScrollButtons);
window.addEventListener('resize', updateScrollButtons);

// ---------- Property Card Carousel ----------
function carouselNav(event, button, direction) {
  event.stopPropagation();
  const container = button.closest('.property-img-wrap').querySelector('.carousel-container');
  const slides = container.querySelectorAll('.carousel-slide');
  const dots = button.closest('.property-img-wrap').querySelectorAll('.carousel-dot');
  
  const currentSlide = Array.from(slides).findIndex(slide => slide.classList.contains('active'));
  let nextSlide = (currentSlide + direction + slides.length) % slides.length;
  
  updateCarousel(slides, dots, nextSlide);
}

function carouselGoTo(event, dot, index) {
  event.stopPropagation();
  const container = dot.closest('.property-img-wrap').querySelector('.carousel-container');
  const slides = container.querySelectorAll('.carousel-slide');
  const dots = dot.closest('.property-img-wrap').querySelectorAll('.carousel-dot');
  
  updateCarousel(slides, dots, index);
}

function updateCarousel(slides, dots, index) {
  slides.forEach((slide, i) => {
    slide.classList.toggle('active', i === index);
  });
  dots.forEach((dot, i) => {
    dot.classList.toggle('active', i === index);
  });
}
