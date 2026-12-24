// AJAX Cart, Wishlist, and Coupon Interactions
document.addEventListener("DOMContentLoaded", () => {
  const csrfToken = window.NEXACART.getCsrfToken();

  const updateBadges = (summary, wishlistCount) => {
    if (summary && typeof summary.item_count !== "undefined") {
      document.querySelectorAll("[data-cart-badge]").forEach((el) => {
        el.textContent = summary.item_count;
        el.classList.toggle("d-none", summary.item_count === 0);
      });
    }
    if (typeof wishlistCount !== "undefined") {
      document.querySelectorAll("[data-wishlist-badge]").forEach((el) => {
        el.textContent = wishlistCount;
        el.classList.toggle("d-none", wishlistCount === 0);
      });
    }
  };

  // Add to cart buttons
  document.addEventListener("click", async (e) => {
    const addBtn = e.target.closest("[data-add-to-cart]");
    if (addBtn) {
      e.preventDefault();
      const productId = addBtn.dataset.productId;
      const qtyInput = addBtn.dataset.qtySelector ? document.querySelector(addBtn.dataset.qtySelector) : null;
      const quantity = qtyInput ? parseInt(qtyInput.value || "1", 10) : parseInt(addBtn.dataset.qty || "1", 10);

      addBtn.classList.add("btn-loading");
      try {
        const res = await fetch("/api/cart/add", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": csrfToken,
          },
          body: JSON.stringify({ product_id: productId, quantity }),
        });
        const data = await res.json();
        if (data.success) {
          updateBadges(data.summary);
          window.NEXACART.showToast(data.message, "success");
        } else {
          window.NEXACART.showToast(data.error || "Could not add item.", "danger");
        }
      } catch {
        window.NEXACART.showToast("Network error adding item to cart.", "danger");
      } finally {
        addBtn.classList.remove("btn-loading");
      }
      return;
    }

    // Wishlist toggle buttons
    const wlBtn = e.target.closest("[data-toggle-wishlist]");
    if (wlBtn) {
      e.preventDefault();
      const productId = wlBtn.dataset.productId;
      try {
        const res = await fetch("/api/wishlist/toggle", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": csrfToken,
          },
          body: JSON.stringify({ product_id: productId }),
        });
        const data = await res.json();
        if (data.success) {
          document.querySelectorAll(`[data-toggle-wishlist][data-product-id="${productId}"]`).forEach((btn) => {
            btn.classList.toggle("active", data.added);
            btn.setAttribute("aria-pressed", data.added ? "true" : "false");
            const icon = btn.querySelector("i");
            if (icon) {
              icon.className = data.added ? "bi bi-heart-fill" : "bi bi-heart";
            }
          });
          updateBadges(null, data.wishlist_count);
          window.NEXACART.showToast(data.message, "dark");
        }
      } catch {
        window.NEXACART.showToast("Failed to update wishlist.", "danger");
      }
    }
  });

  // Cart Page Live Controls
  const cartPage = document.getElementById("cartPageContainer");
  if (cartPage) {
    const syncCartUI = (summary) => {
      updateBadges(summary);
      if (!summary.items.length) {
        window.location.reload();
        return;
      }
      document.getElementById("cartSubtotal").textContent = `₹${summary.subtotal.toFixed(2)}`;
      document.getElementById("cartDiscount").textContent = `-₹${summary.discount.toFixed(2)}`;
      document.getElementById("cartShipping").textContent = summary.shipping === 0 ? "FREE" : `₹${summary.shipping.toFixed(2)}`;
      document.getElementById("cartTax").textContent = `₹${summary.tax.toFixed(2)}`;
      document.getElementById("cartTotal").textContent = `₹${summary.total.toFixed(2)}`;

      const discountRow = document.getElementById("cartDiscountRow");
      if (discountRow) discountRow.classList.toggle("d-none", summary.discount <= 0);

      const fsNotice = document.getElementById("freeShippingNotice");
      if (fsNotice) {
        fsNotice.textContent =
          summary.free_shipping_remaining > 0
            ? `Add ₹${summary.free_shipping_remaining.toFixed(2)} more for free express shipping.`
            : "You unlocked FREE Express Shipping!";
      }

      summary.items.forEach((it) => {
        const lineEl = document.querySelector(`[data-line-total="${it.product_id}"]`);
        if (lineEl) lineEl.textContent = `₹${it.line_total.toFixed(2)}`;
        const qtyInput = document.querySelector(`[data-cart-qty="${it.product_id}"]`);
        if (qtyInput) qtyInput.value = it.quantity;
      });
    };

    cartPage.addEventListener("click", async (e) => {
      const decBtn = e.target.closest("[data-qty-dec]");
      const incBtn = e.target.closest("[data-qty-inc]");
      const remBtn = e.target.closest("[data-cart-remove]");

      if (decBtn || incBtn) {
        const pid = (decBtn || incBtn).dataset.productId;
        const input = document.querySelector(`[data-cart-qty="${pid}"]`);
        let qty = parseInt(input.value || "1", 10) + (incBtn ? 1 : -1);
        if (qty < 1) qty = 0;

        const res = await fetch("/api/cart/update", {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken },
          body: JSON.stringify({ product_id: pid, quantity: qty }),
        });
        const data = await res.json();
        if (data.success) {
          if (qty === 0) {
            document.querySelector(`[data-cart-row="${pid}"]`)?.remove();
          }
          syncCartUI(data.summary);
        } else {
          window.NEXACART.showToast(data.error || "Could not update quantity.", "danger");
        }
      } else if (remBtn) {
        const pid = remBtn.dataset.productId;
        const res = await fetch("/api/cart/remove", {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken },
          body: JSON.stringify({ product_id: pid }),
        });
        const data = await res.json();
        if (data.success) {
          document.querySelector(`[data-cart-row="${pid}"]`)?.remove();
          syncCartUI(data.summary);
          window.NEXACART.showToast("Item removed from cart.", "dark");
        }
      }
    });

    const couponForm = document.getElementById("couponForm");
    if (couponForm) {
      couponForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const code = document.getElementById("couponCodeInput").value.trim();
        const res = await fetch("/api/cart/coupon", {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken },
          body: JSON.stringify({ code, action: "apply" }),
        });
        const data = await res.json();
        const msgBox = document.getElementById("couponFeedback");
        if (data.success) {
          msgBox.innerHTML = `<span class="text-success small"><i class="bi bi-check-circle me-1"></i>${data.message}</span>`;
          syncCartUI(data.summary);
        } else {
          msgBox.innerHTML = `<span class="text-danger small"><i class="bi bi-exclamation-circle me-1"></i>${data.error}</span>`;
        }
      });
    }

    const removeCouponBtn = document.getElementById("removeCouponBtn");
    if (removeCouponBtn) {
      removeCouponBtn.addEventListener("click", async () => {
        const res = await fetch("/api/cart/coupon", {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken },
          body: JSON.stringify({ action: "remove" }),
        });
        const data = await res.json();
        if (data.success) window.location.reload();
      });
    }
  }
});
