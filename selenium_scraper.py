from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time

ECOURTS_URL = "https://services.ecourts.gov.in/ecourtindia_v6/"

def search_case_by_cnr(cnr_number):
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.get(ECOURTS_URL)
    wait = WebDriverWait(driver, 10)
    time.sleep(2)

    # Try to close modal dialog if present
    try:
        modal = driver.find_element(By.ID, "validateError")
        if modal.is_displayed():
            close_btn = modal.find_element(By.CSS_SELECTOR, ".close, [data-bs-dismiss='modal']")
            close_btn.click()
            time.sleep(1)
    except Exception:
        pass

    # Try to find CNR input directly
    try:
        cnr_input = wait.until(EC.presence_of_element_located((By.ID, "cnrno")))
        cnr_input.clear()
        cnr_input.send_keys(cnr_number)
    except Exception:
        # If not found, try clicking the menu and retry
        try:
            cnr_menu = wait.until(EC.element_to_be_clickable((By.ID, "leftPaneMenuCnr")))
            cnr_menu.click()
            time.sleep(2)
            cnr_input = wait.until(EC.presence_of_element_located((By.ID, "cnrno")))
            cnr_input.clear()
            cnr_input.send_keys(cnr_number)
        except Exception as e:
            print("Could not find CNR input even after menu click:", e)
            driver.quit()
            return None

    print("Please solve the CAPTCHA and click 'Go' in the browser.")
    input("Press Enter here after the case details page has loaded...")

    html = driver.page_source
    with open("last_case_selenium.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Saved page HTML to last_case_selenium.html")
    driver.quit()
    return html

if __name__ == "__main__":
    cnr = input("Enter CNR number: ")
    search_case_by_cnr(cnr)
