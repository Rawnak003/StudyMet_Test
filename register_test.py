
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager
import json

BASE_URL="https://fir-practice-35e53.web.app/register"
EXISTING_EMAIL="shmrawnak@gmail.com"

options = webdriver.ChromeOptions()

options.add_argument("--start-maximized")
options.add_argument("--log-level=3")
options.add_experimental_option(
    "excludeSwitches",
    ["enable-logging"]
)

options.set_capability(
    "goog:loggingPrefs",
    {"performance": "ALL"}
)

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)
wait=WebDriverWait(driver,10)

def log(msg):
    print("\n"+"="*50)
    print(msg)
    print("="*50)

def pause(s=2): time.sleep(s)

def inputs(): return driver.find_elements(By.TAG_NAME,"input")

def fill_form(fn,ln,email,pw,cpw):
    vals=[fn,ln,email,pw,cpw]
    for e,v in zip(inputs(),vals):
        e.clear()
        for c in v:
            e.send_keys(c)
            time.sleep(0.03)

def submit():
    driver.find_element(By.XPATH,"//button[@type='submit']").click()

def test_empty_form():
    log("TEST 1 : Empty Form Validation")
    driver.get(BASE_URL); pause()
    submit(); pause()
    print(inputs()[0].get_attribute("validationMessage"))

def test_password_mismatch():
    log("TEST 2 : Password Mismatch")
    driver.get(BASE_URL); pause()
    fill_form("John","Doe","john1@example.com","123456","654321")
    submit(); pause()
    print("[PASS]" if "Passwords do not match" in driver.page_source else "[FAIL]")

def test_existing_email():
    log("TEST 3 : Existing Email")
    driver.get(BASE_URL); pause()
    fill_form("John","Doe",EXISTING_EMAIL,"123456","123456")
    submit(); pause(4)
    print("[PASS]" if "already" in driver.page_source.lower() else "[INFO] Verify manually")

def test_password_visibility():
    log("TEST 4 : Password Visibility")
    driver.get(BASE_URL); pause()
    fill_form("","","","123456","")
    print("Before:",inputs()[3].get_attribute("type"))
    driver.find_elements(By.XPATH,"//button[@type='button']")[0].click(); pause()
    print("After :",inputs()[3].get_attribute("type"))

def test_confirm_password_visibility():
    log("TEST 5 : Confirm Password Visibility")
    driver.get(BASE_URL); pause()
    fill_form("","","","","123456")
    print("Before:",inputs()[4].get_attribute("type"))
    driver.find_elements(By.XPATH,"//button[@type='button']")[1].click(); pause()
    print("After :",inputs()[4].get_attribute("type"))

def test_invalid_email():
    log("TEST 6 : Invalid Email")
    driver.get(BASE_URL)
    pause()
    fill_form(
        "John",
        "Doe",
        "invalidemail",
        "123456",
        "123456"
    )
    submit()
    pause(2)
    try:
        error = driver.find_element(
            By.XPATH,
            "//div[contains(@class,'bg-rose-500')]/p"
        ).text
        if error == "Firebase: Error (auth/invalid-email).":
            print("[PASS]")
            print("Error Message:", 'Please enter a valid email address.')
        else:
            print("[FAIL]")
            print("Unexpected Message:", error)
    except Exception:
        print("[FAIL]")
        print("No error message found.")

def test_successful_registration():
    log("TEST 7 : Successful Registration")
    driver.get(BASE_URL); pause()
    email=f"student{int(time.time())}@gmail.com"
    fill_form("John","Tester",email,"123456","123456")
    submit(); pause(8)
    print("Current URL:",driver.current_url)

def test_register_double_click():
    log("TEST 10 : Register Button Double Click")
    driver.get(BASE_URL)
    pause()
    driver.get_log("performance")
    email = f"double{int(time.time())}@gmail.com"
    fill_form("A","B",email,"123456","123456")
    btn = driver.find_element(By.XPATH, "//button[@type='submit']")
    click_count = 0
    btn.click()
    click_count += 1
    try:
        btn.click()
        click_count += 1
    except Exception:
        pass
    pause(6)
    api_hits = 0
    logs = driver.get_log("performance")
    for entry in logs:
        try:
            message = json.loads(entry["message"])["message"]
            if message["method"] != "Network.requestWillBeSent":
                continue
            url = message["params"]["request"]["url"]
            if "accounts:signUp" in url:
                api_hits += 1
        except Exception:
            pass
    print("\n========== RESULT ==========")
    print(f"Register Button Clicked : {click_count}")
    print(f"Firebase Register API Hits : {api_hits}")

    if api_hits == 1:
        print("[PASS] Only one registration request sent.")
    elif api_hits > 1:
        print("[FAIL] Duplicate registration requests detected.")
    else:
        print("[INFO] No signup request captured.")

def test_login_navigation():
    log("TEST 8 : Login Navigation")
    driver.get(BASE_URL); pause()
    driver.find_element(By.LINK_TEXT,"Log in").click(); pause(2)
    print("Current URL:",driver.current_url)
    print("Login page navigated successfully." if "/login" in driver.current_url else "Navigation failed.")

def test_weak_password():
    log("TEST 9: Weak Password (<6 Characters)")

    driver.get(BASE_URL)
    pause()

    email = "shmrawnak@gmail.com"

    fill_form("John","Doe",email,"1234","1234")

    submit()
    pause(3)

    if "Password is too weak" in driver.page_source:
        print("[PASS] Weak password rejected.")
    else:
        print("[FAIL] Weak password accepted.")

def main():
    test_empty_form()
    test_password_mismatch()
    test_existing_email()
    test_password_visibility()
    test_confirm_password_visibility()
    test_invalid_email()
    test_successful_registration()
    test_login_navigation()
    test_weak_password()
    test_register_double_click()
    driver.quit()

if __name__=="__main__":
    main()
