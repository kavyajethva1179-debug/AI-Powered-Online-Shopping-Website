"""Capture real browser screenshots of the live NexaCart storefront and Admin Dashboard."""
import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

ROOT = Path(__file__).resolve().parent.parent
SHOT_DIR = ROOT / "docs" / "screenshots"
BASE_URL = "http://127.0.0.1:5000"


def _make_driver(width: int = 1440, height: int = 900) -> webdriver.Chrome:
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument(f"--window-size={width},{height}")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--hide-scrollbars")
    return webdriver.Chrome(options=opts)


def capture_all() -> None:
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    driver = _make_driver(1440, 900)

    try:
        # 1. Home page
        driver.get(f"{BASE_URL}/")
        time.sleep(1.4)
        driver.save_screenshot(str(SHOT_DIR / "01_home.png"))

        # 2. Shop page
        driver.get(f"{BASE_URL}/shop")
        time.sleep(1.2)
        driver.save_screenshot(str(SHOT_DIR / "02_shop.png"))

        # 3. Product detail page
        driver.get(f"{BASE_URL}/product/aether-anc-headphones")
        time.sleep(1.2)
        driver.save_screenshot(str(SHOT_DIR / "03_product_detail.png"))

        # Add item to cart via UI button and open Cart
        add_btn = driver.find_element(By.CSS_SELECTOR, "[data-add-to-cart]")
        add_btn.click()
        time.sleep(0.8)

        # 4. Login as Customer & view Cart + Checkout
        driver.get(f"{BASE_URL}/login")
        time.sleep(0.8)
        driver.find_element(By.ID, "loginEmail").send_keys("customer@nexacart.demo")
        driver.find_element(By.ID, "loginPassword").send_keys("Customer@123")
        driver.find_element(By.CSS_SELECTOR, "#mainContent form button[type='submit']").click()
        time.sleep(1.0)

        driver.get(f"{BASE_URL}/cart")
        time.sleep(1.0)
        # Apply promo code WELCOME10 if coupon input exists
        try:
            c_inp = driver.find_element(By.ID, "couponCodeInput")
            if not c_inp.get_attribute("value"):
                c_inp.send_keys("WELCOME10")
                driver.find_element(By.CSS_SELECTOR, "#couponForm button[type='submit']").click()
                time.sleep(0.9)
        except Exception:
            pass
        driver.save_screenshot(str(SHOT_DIR / "04_cart.png"))

        # 5. Checkout page
        driver.get(f"{BASE_URL}/checkout")
        time.sleep(1.0)
        driver.save_screenshot(str(SHOT_DIR / "05_checkout.png"))

        # 6. Order Tracking page
        driver.get(f"{BASE_URL}/track-order?code=NV-2026-10042")
        time.sleep(1.0)
        driver.save_screenshot(str(SHOT_DIR / "06_order_tracking.png"))

        # 7. Admin Login -> Admin Dashboard (with Chart.js)
        driver.get(f"{BASE_URL}/admin/login")
        WebDriverWait(driver, 8).until(EC.visibility_of_element_located((By.ID, "admId")))
        driver.execute_script(
            "document.getElementById('admId').value = 'admin@nexacart.demo';"
            "document.getElementById('admPw').value = 'Admin@123';"
            "document.querySelector('form').submit();"
        )
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "revenueChart")))
        time.sleep(1.8)
        driver.save_screenshot(str(SHOT_DIR / "07_admin_dashboard.png"))

        # 8. Mobile Home Responsive View (390x844)
        driver.set_window_size(390, 844)
        driver.get(f"{BASE_URL}/")
        time.sleep(1.2)
        driver.save_screenshot(str(SHOT_DIR / "08_mobile_home.png"))

        # 9. Desktop AI Concierge Open State
        driver.set_window_size(1440, 900)
        driver.get(f"{BASE_URL}/")
        WebDriverWait(driver, 8).until(EC.element_to_be_clickable((By.ID, "aiLauncherBtn")))
        driver.execute_script("document.getElementById('aiLauncherBtn').click();")
        WebDriverWait(driver, 5).until(EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-ai-prompt]")))
        driver.find_element(By.CSS_SELECTOR, "[data-ai-prompt]").click()
        time.sleep(1.5)
        driver.save_screenshot(str(SHOT_DIR / "09_ai_concierge.png"))

        print("Captured 9 real screenshots in", SHOT_DIR)
    finally:
        driver.quit()


if __name__ == "__main__":
    capture_all()
