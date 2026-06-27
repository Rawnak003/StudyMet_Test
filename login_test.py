import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "https://fir-practice-35e53.web.app/login"

VALID_EMAIL = "shmrawnak@gmail.com"
VALID_PASSWORD = "12345678"

WRONG_EMAIL = "wrong@gmail.com"
WRONG_PASSWORD = "wrongpassword"

options = webdriver.ChromeOptions()

options.add_argument("--start-maximized")
options.add_argument("--log-level=3")
options.add_experimental_option(
    "excludeSwitches",
    ["enable-logging"]
)

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

wait = WebDriverWait(driver, 10)


def log(msg):
    print("\n" + "=" * 50)
    print(msg)
    print("=" * 50)


def pause(s=2):
    time.sleep(s)


def inputs():
    return driver.find_elements(By.TAG_NAME, "input")


def fill_login(email, password):
    vals = [email, password]

    for e, v in zip(inputs(), vals):
        e.clear()
        for c in v:
            e.send_keys(c)
            time.sleep(0.03)


def submit():
    driver.find_element(By.XPATH, "//button[@type='submit']").click()


# ==========================================================
# TEST 1
# ==========================================================

def test_empty_form():
    log("TEST 1 : Empty Form Validation")

    driver.get(BASE_URL)
    pause()

    submit()
    pause()

    print(inputs()[0].get_attribute("validationMessage"))


# ==========================================================
# TEST 2
# ==========================================================

def test_wrong_email():
    log("TEST 2 : Wrong Email + Valid Password")

    driver.get(BASE_URL)
    pause()

    fill_login(
        WRONG_EMAIL,
        VALID_PASSWORD
    )

    submit()
    pause(4)

    if "invalid" in driver.page_source.lower():
        print("[PASS]")
    else:
        print("[INFO] Verify manually")


# ==========================================================
# TEST 3
# ==========================================================

def test_wrong_password():
    log("TEST 3 : Valid Email + Wrong Password")

    driver.get(BASE_URL)
    pause()

    fill_login(
        VALID_EMAIL,
        WRONG_PASSWORD
    )

    submit()
    pause(4)

    if "invalid" in driver.page_source.lower():
        print("[PASS]")
    else:
        print("[INFO] Verify manually")


# ==========================================================
# TEST 4
# ==========================================================

def test_password_visibility():
    log("TEST 4 : Password Visibility")

    driver.get(BASE_URL)
    pause()

    fill_login("", "123456")

    print("Before:", inputs()[1].get_attribute("type"))

    driver.find_element(
        By.XPATH,
        "//button[@type='button']"
    ).click()

    pause()

    print("After :", inputs()[1].get_attribute("type"))


# ==========================================================
# TEST 5
# ==========================================================

def test_forgot_password_navigation():
    log("TEST 5 : Forgot Password Navigation")

    driver.get(BASE_URL)
    pause(2)

    forgot_button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//a[contains(text(),'Forgot')]")
        )
    )

    forgot_button.click()
    pause(3)

    current_url = driver.current_url

    print("Current URL:", current_url)

    if current_url == "https://fir-practice-35e53.web.app/forgot-password":
        print("[PASS] Forgot password navigation correct")
    else:
        print("[FAIL] Forgot password navigation failed")


# ==========================================================
# TEST 6
# ==========================================================

def test_create_account_navigation():
    log("TEST 6 : Create Account Navigation")

    driver.get(BASE_URL)
    pause(2)

    create_button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//a[contains(text(),'Create one')]")
        )
    )

    create_button.click()
    pause(3)

    current_url = driver.current_url

    print("Current URL:", current_url)

    if current_url == "https://fir-practice-35e53.web.app/register":
        print("[PASS] Register navigation correct")
    else:
        print("[FAIL] Register navigation failed")


# ==========================================================
# TEST 7
# ==========================================================

def test_successful_login():
    log("TEST 7 : Successful Login")

    driver.get(BASE_URL)
    pause()

    fill_login(
        VALID_EMAIL,
        VALID_PASSWORD
    )

    submit()

    pause(6)

    print("Current URL:", driver.current_url)

    if "/home" in driver.current_url:
        print("[PASS] Login Successful")
    else:
        print("[FAIL] Login Failed")


# ==========================================================
# MAIN
# ==========================================================

def main():
    test_empty_form()
    test_wrong_email()
    test_wrong_password()
    test_password_visibility()
    test_forgot_password_navigation()
    test_create_account_navigation()
    test_successful_login()

    driver.quit()


if __name__ == "__main__":
    main()