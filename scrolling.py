from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import time
import json
import csv


# ====== SETUP ======
service = Service(r"C:\Users\DELL\Projects\scrapy_projects\selenium\chromedriver.exe")
driver = webdriver.Chrome(service=service)
wait = WebDriverWait(driver, 15)

driver.get("https://scrapingcourse.com/infinite-scrolling")

print("🚀 Starting scraper...")

# ====== SMART SCROLLING ======
products_seen = set()
scroll_pause = 2
max_attempts = 5
attempts = 0

while True:
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(scroll_pause)

    products = driver.find_elements(By.CSS_SELECTOR, ".product-item")
    current_count = len(products)

    print(f"📦 Loaded products: {current_count}")

    if current_count == len(products_seen):
        attempts += 1
        print(f"⚠️ No new products detected (attempt {attempts})")
    else:
        attempts = 0

    if attempts >= max_attempts:
        print("✅ Reached end of page")
        break

    products_seen = set(range(current_count))


# ====== EXTRACTION ======
data = []

products = driver.find_elements(By.CSS_SELECTOR, ".product-item")

for idx, product in enumerate(products):
    try:
        name = product.find_element(By.CSS_SELECTOR, ".product-name").text.strip()
    except:
        name = None

    try:
        price_el = product.find_element(By.CSS_SELECTOR, ".product-price")
        price_text = price_el.text.strip().replace("$", "").replace(",", "")
        price = float(price_text) if price_text else None
    except:
        price = None

    try:
        link = product.find_element(By.TAG_NAME, "a").get_attribute("href")
    except:
        link = None

    try:
        image = product.find_element(By.TAG_NAME, "img").get_attribute("src")
    except:
        image = None

    item = {
        "id": idx + 1,
        "name": name,
        "price": price,
        "link": link,
        "image": image
    }

    data.append(item)


print(f"\n✅ Total products scraped: {len(data)}")


# ====== SAVE JSON ======
with open("products.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4, ensure_ascii=False)


# ====== SAVE CSV ======
with open("products.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["id", "name", "price", "link", "image"])
    writer.writeheader()
    writer.writerows(data)


print("💾 Data saved to products.json & products.csv")

driver.quit()