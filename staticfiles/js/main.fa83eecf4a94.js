document.addEventListener("DOMContentLoaded", () => {
  const header = document.getElementById("siteHeader");
  const menuToggle = document.getElementById("menuToggle");
  const mobileDrawer = document.getElementById("mobileDrawer");
  const mobileLinks = document.querySelectorAll(".mobile-link");
  const navLinks = document.querySelectorAll(".nav-link");
  const sections = document.querySelectorAll("main section[id]");
  const revealItems = document.querySelectorAll(".reveal");
  const parallaxItems = document.querySelectorAll("[data-parallax]");

  // 1. Sticky header scroll state & subtle hero parallax
  const onScroll = () => {
    const scrollY = window.scrollY;
    if (header) {
      header.classList.toggle("is-scrolled", scrollY > 24);
    }

    parallaxItems.forEach((el) => {
      const speed = parseFloat(el.dataset.parallax || "0");
      el.style.transform = `translate3d(0, ${scrollY * speed}px, 0)`;
    });
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // 2. Mobile drawer toggle
  const setDrawerOpen = (open) => {
    if (!menuToggle || !mobileDrawer) return;
    menuToggle.setAttribute("aria-expanded", String(open));
    mobileDrawer.setAttribute("aria-hidden", String(!open));
    mobileDrawer.classList.toggle("is-open", open);
    document.body.style.overflow = open ? "hidden" : "";
  };

  if (menuToggle) {
    menuToggle.addEventListener("click", () => {
      const isOpen = menuToggle.getAttribute("aria-expanded") === "true";
      setDrawerOpen(!isOpen);
    });
  }

  mobileLinks.forEach((link) => {
    link.addEventListener("click", () => setDrawerOpen(false));
  });

  // 3. Active navigation highlight on scroll
  if ("IntersectionObserver" in window && sections.length) {
    const navObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            const id = entry.target.getAttribute("id");
            navLinks.forEach((link) => {
              link.classList.toggle("is-active", link.dataset.section === id);
            });
          }
        });
      },
      { rootMargin: "-40% 0px -50% 0px" }
    );
    sections.forEach((sec) => navObserver.observe(sec));
  }

  // 4. Reveal-on-scroll animations
  if ("IntersectionObserver" in window && revealItems.length) {
    const revealObserver = new IntersectionObserver(
      (entries, observer) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12 }
    );
    revealItems.forEach((item) => revealObserver.observe(item));
  } else {
    revealItems.forEach((item) => item.classList.add("is-visible"));
  }

  // 5. Work & Hobbies category filtering
  const filterTabs = document.querySelectorAll(".filter-tab");
  const workCards = document.querySelectorAll(".work-card");

  filterTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const filter = tab.dataset.filter;
      filterTabs.forEach((t) => {
        const active = t === tab;
        t.classList.toggle("is-active", active);
        t.setAttribute("aria-selected", String(active));
      });

      workCards.forEach((card) => {
        const match = filter === "all" || card.dataset.category === filter;
        card.classList.toggle("is-hidden", !match);
      });
    });
  });

  // 6. Activity / Work detail modal
  const modal = document.getElementById("activityModal");
  const modalBackdrop = document.getElementById("modalBackdrop");
  const modalClose = document.getElementById("modalClose");
  const modalImage = document.getElementById("modalImage");
  const modalCategory = document.getElementById("modalCategory");
  const modalTitle = document.getElementById("modalTitle");
  const modalDescription = document.getElementById("modalDescription");
  const modalTags = document.getElementById("modalTags");

  const openModal = (card) => {
    if (!modal) return;
    modalImage.src = card.dataset.image || "";
    modalImage.alt = card.dataset.title || "";
    modalCategory.textContent = card.dataset.categoryLabel || "";
    modalTitle.textContent = card.dataset.title || "";
    modalDescription.textContent = card.dataset.description || "";

    modalTags.innerHTML = "";
    (card.dataset.highlights || "")
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean)
      .forEach((tagText) => {
        const span = document.createElement("span");
        span.className = "tag";
        span.textContent = tagText;
        modalTags.appendChild(span);
      });

    modal.classList.add("is-open");
    modal.setAttribute("aria-hidden", "false");
    document.body.style.overflow = "hidden";
  };

  const closeModal = () => {
    if (!modal) return;
    modal.classList.remove("is-open");
    modal.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
  };

  workCards.forEach((card) => {
    card.addEventListener("click", () => openModal(card));
    card.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        openModal(card);
      }
    });
  });

  if (modalClose) modalClose.addEventListener("click", closeModal);
  if (modalBackdrop) modalBackdrop.addEventListener("click", closeModal);
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      closeModal();
      setDrawerOpen(false);
    }
  });

  // 7. Copy-to-clipboard with toast notification
  const toast = document.getElementById("toast");
  let toastTimer = null;

  const showToast = (msg) => {
    if (!toast) return;
    toast.textContent = msg;
    toast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      toast.hidden = true;
    }, 2400);
  };

  document.querySelectorAll(".copy-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const value = btn.dataset.copy || "";
      try {
        await navigator.clipboard.writeText(value);
        showToast(`Copied "${value}" to clipboard`);
      } catch {
        showToast("Unable to copy automatically");
      }
    });
  });

  // 8. AJAX Contact Form submission with inline validation
  const contactForm = document.getElementById("contactForm");
  const formStatus = document.getElementById("formStatus");
  const submitBtn = document.getElementById("submitBtn");

  const clearErrors = () => {
    document.querySelectorAll(".field-error").forEach((el) => {
      el.textContent = "";
    });
    if (formStatus) {
      formStatus.hidden = true;
      formStatus.className = "form-alert";
      formStatus.textContent = "";
    }
  };

  if (contactForm) {
    contactForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearErrors();

      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.querySelector(".btn-label").textContent = "Sending...";
      }

      try {
        const formData = new FormData(contactForm);
        const response = await fetch(contactForm.action, {
          method: "POST",
          body: formData,
          headers: {
            "X-Requested-With": "XMLHttpRequest",
            Accept: "application/json",
          },
        });

        const data = await response.json();

        if (response.ok && data.success) {
          formStatus.textContent = data.message || "Message sent successfully!";
          formStatus.classList.add("form-alert-success");
          formStatus.hidden = false;
          contactForm.reset();
        } else {
          if (data.errors) {
            Object.entries(data.errors).forEach(([field, messages]) => {
              const errEl = document.querySelector(`[data-error-for="${field}"]`);
              if (errEl && Array.isArray(messages) && messages.length) {
                errEl.textContent = messages[0];
              }
            });
          }
          formStatus.textContent = "Please check the highlighted fields and try again.";
          formStatus.classList.add("form-alert-error");
          formStatus.hidden = false;
        }
      } catch {
        formStatus.textContent = "Network error. Please try again in a moment.";
        formStatus.classList.add("form-alert-error");
        formStatus.hidden = false;
      } finally {
        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.querySelector(".btn-label").textContent = "Send Message";
        }
      }
    });
  }
});
