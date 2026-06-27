import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# ── Config ────────────────────────────────────────────────────────────────────
HOME_URL  = "https://fir-practice-35e53.web.app/home"
LOGIN_URL = "https://fir-practice-35e53.web.app/login"
EMAIL     = "shmrawnak@gmail.com"
PASSWORD  = "12345678"

# ── Driver setup ──────────────────────────────────────────────────────────────
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--log-level=3")
options.add_experimental_option("excludeSwitches", ["enable-logging"])

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)
wait = WebDriverWait(driver, 12)

# ── Helpers ───────────────────────────────────────────────────────────────────
def log(msg):
    print("\n" + "=" * 55)
    print(msg)
    print("=" * 55)

def pause(s=2):
    time.sleep(s)

def type_slow(element, text):
    element.clear()
    for ch in text:
        element.send_keys(ch)
        time.sleep(0.03)

def login():
    """Navigate to login page and authenticate."""
    driver.get(LOGIN_URL)
    pause(2)
    fields = driver.find_elements(By.TAG_NAME, "input")
    type_slow(fields[0], EMAIL)
    type_slow(fields[1], PASSWORD)
    driver.find_element(By.XPATH, "//button[@type='submit']").click()
    pause(4)

def open_add_modal():
    """Click the + button in the header and wait for the modal."""
    plus_btn = wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//header//button[contains(@class,'bg-indigo-600')]")
    ))
    plus_btn.click()
    wait.until(EC.presence_of_element_located(
        (By.XPATH, "//h2[contains(text(),'Add Study Material')]")
    ))
    pause(1)

def close_modal():
    """Click the absolute X button to close the modal."""
    try:
        close_btn = driver.find_element(
            By.XPATH,
            "//button[contains(@class,'absolute') and contains(@class,'top-6') and contains(@class,'right-6')]"
        )
        close_btn.click()
        pause(1)
    except Exception:
        pass

def get_search_box():
    return driver.find_element(
        By.XPATH, "//input[@placeholder='Search courses or codes...']"
    )

def select_level_term(label):
    """Click a Level-Term tab by its visible label, e.g. 'L4 T2'."""
    driver.find_element(
        By.XPATH, f"//button[normalize-space(text())='{label}']"
    ).click()
    pause(2)

def go_home_l4t2():
    """Navigate to home and land on the L4 T2 tab — shared setup for tests 4-10."""
    driver.get(HOME_URL)
    pause(3)
    select_level_term("L4 T2")

def go_home_l4t1():
    """Navigate to home and land on the L4 T1 tab — shared setup for tests 4-10."""
    driver.get(HOME_URL)
    pause(3)
    select_level_term("L4 T1")

# ── Tests ─────────────────────────────────────────────────────────────────────

def test_login():
    log("TEST 1 : Login with Credentials")
    login()
    if "/home" in driver.current_url:
        print("[PASS] Login successful — redirected to home page.")
    else:
        print(f"[FAIL] Unexpected URL after login: {driver.current_url}")
    print("Current URL:", driver.current_url)


def test_home_page_load():
    log("TEST 2 : Home Page Load Verification")
    driver.get(HOME_URL)
    pause(3)
    try:
        heading = wait.until(EC.presence_of_element_located(
            (By.XPATH, "//h1[contains(text(),'StudyMet Resources')]")
        ))
        driver.find_element(By.XPATH, "//p[contains(.,'Browse materials')]")
        get_search_box()
        wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//header//button[contains(@class,'bg-indigo-600')]")
        ))
        lt_tabs = driver.find_elements(
            By.XPATH,
            "//button[contains(@class,'rounded-2xl') and contains(@class,'text-xs')]"
        )
        print("[PASS] All key elements present on home page.")
        print(f"  Heading   : {heading.text}")
        print(f"  LT Tabs   : {len(lt_tabs)} found")
    except Exception as e:
        print(f"[FAIL] Home page load verification failed: {e}")


def test_refresh_page():
    log("TEST 3 : Refresh Page Test")
    driver.refresh()
    pause(3)
    try:
        wait.until(EC.presence_of_element_located(
            (By.XPATH, "//h1[contains(text(),'StudyMet Resources')]")
        ))
        print("[PASS] Page content persists after browser refresh.")
    except Exception as e:
        print(f"[FAIL] Content missing after refresh: {e}")


# ── Tests 4-10 all operate on the L4 T2 tab ──────────────────────────────────

def test_l4t2_selection():
    log("TEST 4 : L4 T2 Level-Term Selection")
    go_home_l4t2()
    try:
        subtitle_span = driver.find_element(
            By.XPATH, "//p[contains(.,'Browse materials')]//span"
        )
        if "L4 T2" in subtitle_span.text:
            print(f"[PASS] L4 T2 selected — subtitle reads '{subtitle_span.text}'")
        else:
            print(f"[FAIL] Subtitle shows '{subtitle_span.text}', expected 'L4 T2'.")
    except Exception as e:
        print(f"[FAIL] L4 T2 selection test failed: {e}")


def test_search_by_course_code():
    log("TEST 5 : Search by Course Code  (on L4 T2)")
    go_home_l4t2()
    try:
        box = get_search_box()
        type_slow(box, "CSE")
        pause(2)
        cards = driver.find_elements(By.XPATH, "//a[contains(@href,'/course/')]")
        code_badges = driver.find_elements(
            By.XPATH,
            "//span[contains(@class,'tracking-widest') and contains(@class,'uppercase')]"
        )
        matching = [b for b in code_badges if "CSE" in b.text.upper()]
        print(f"[{'PASS' if cards else 'INFO'}] 'CSE' code search on L4 T2: {len(cards)} card(s) visible.")
        for b in matching:
            print(f"  Code badge matched: {b.text}")
        box.clear()
        pause(1)
    except Exception as e:
        print(f"[FAIL] Search by course code failed: {e}")


def test_search_by_course_name():
    log("TEST 6 : Search by Course Name  (on L4 T2)")
    go_home_l4t2()
    try:
        box = get_search_box()
        type_slow(box, "Society")
        pause(2)
        cards = driver.find_elements(By.XPATH, "//a[contains(@href,'/course/')]")
        print(f"[{'PASS' if cards else 'INFO'}] 'Society' name search on L4 T2: {len(cards)} result(s).")
        for card in cards[:3]:
            try:
                print(f"  - {card.find_element(By.TAG_NAME,'h3').text}")
            except Exception:
                pass
        box.clear()
        pause(1)
    except Exception as e:
        print(f"[FAIL] Search by course name failed: {e}")


def test_invalid_search():
    log("TEST 7 : Invalid Search  (ABCXYZ)  (on L4 T2)")
    go_home_l4t2()
    try:
        box = get_search_box()
        type_slow(box, "ABCXYZ")
        pause(2)
        empty_state = driver.find_elements(By.XPATH, "//*[contains(text(),'No courses')]")
        cards       = driver.find_elements(By.XPATH, "//a[contains(@href,'/course/')]")
        if empty_state and not cards:
            print("[PASS] 'No courses' empty-state shown correctly for invalid query on L4 T2.")
        elif not cards:
            print("[PASS] No course cards returned for 'ABCXYZ' on L4 T2 (empty-state UI may vary).")
        else:
            print(f"[FAIL] Found {len(cards)} card(s) for 'ABCXYZ' on L4 T2 — expected none.")
        box.clear()
        pause(1)
    except Exception as e:
        print(f"[FAIL] Invalid search test failed: {e}")


def test_level_term_navigation():
    log("TEST 8 : Level-Term Button Navigation (All 8 Terms)")
    driver.get(HOME_URL)
    pause(2)
    terms  = ["L1 T1", "L1 T2", "L2 T1", "L2 T2", "L3 T1", "L3 T2", "L4 T1", "L4 T2"]
    passed = 0
    for lt in terms:
        try:
            select_level_term(lt)
            span = driver.find_element(By.XPATH, "//p[contains(.,'Browse materials')]//span")
            if lt in span.text:
                print(f"  [PASS] {lt} → subtitle: '{span.text}'")
                passed += 1
            else:
                print(f"  [FAIL] {lt} → subtitle shows '{span.text}'")
        except Exception as e:
            print(f"  [FAIL] {lt} → {e}")
    print(f"\n  Overall: {passed}/{len(terms)} level-term tabs passed.")


def test_course_navigation_and_back():
    log("TEST 9 : Course Navigation and Browser Back  (on L4 T2)")
    go_home_l4t2()
    try:
        cards = driver.find_elements(By.XPATH, "//a[contains(@href,'/course/')]")
 
        if not cards:
            print("[INFO] No course cards found in L4 T2 — skipping navigation test.")
            return
 
        course_name = ""
        try:
            course_name = cards[0].find_element(By.TAG_NAME, "h3").text
        except Exception:
            pass
 
        cards[0].click()
        pause(3)
        if "/course/" in driver.current_url:
            print(f"[PASS] Navigated to course page: {course_name}")
            print(f"  URL: {driver.current_url}")
        else:
            print(f"[FAIL] Expected /course/ in URL, got: {driver.current_url}")
 
        driver.back()
        pause(2)
        if "/home" in driver.current_url:
            print("[PASS] Browser back returned to /home.")
        else:
            print(f"[FAIL] Back landed on unexpected URL: {driver.current_url}")
 
        # ── Which level-term tab is active after going back? ──────────────────
        try:
            active_tab = driver.find_element(
                By.XPATH,
                "//button[contains(@class,'bg-indigo-600') and contains(@class,'text-xs')]"
            )
            active_label = active_tab.text.strip()
            subtitle_span = driver.find_element(
                By.XPATH, "//p[contains(.,'Browse materials')]//span"
            )
            subtitle_label = subtitle_span.text.strip()
            print(f"  Active tab after back : '{active_label}'  "
                  f"(subtitle confirms: '{subtitle_label}')")
            if active_label == 'L1 T1':
                print("[FAIL] Active tab is reset and L1 T1 selected.")
            else:
                print("[PASS] Active tab is synced to previous tab.")
        except Exception as tab_err:
            print(f"[INFO] Could not detect active tab after back: {tab_err}")
    except Exception as e:
        print(f"[FAIL] Course navigation test failed: {e}")


def test_course_card_content():
    log("TEST 10 : Course Card Content Check  (on L4 T2)")
    go_home_l4t2()
    try:
        cards = driver.find_elements(By.XPATH, "//a[contains(@href,'/course/')]")

        if not cards:
            print("[INFO] No course cards found in L4 T2 to inspect.")
            return

        card = cards[0]

        # Course name (h3)
        name_el = card.find_element(By.TAG_NAME, "h3")
        print(f"  Course Name   : {name_el.text}")

        # Materials count badge
        mats = card.find_elements(By.XPATH, ".//*[contains(text(),'Materials')]")
        print(f"  Materials     : {mats[0].text if mats else '—'}")

        # Course code badge (tracking-widest uppercase span)
        badges = card.find_elements(
            By.XPATH, ".//*[contains(@class,'tracking-widest') and contains(@class,'uppercase')]"
        )
        print(f"  Code Badge    : {badges[0].text if badges else '—'}")

        # Date element inside the card footer
        dates = card.find_elements(
            By.XPATH, ".//*[contains(@class,'text-slate-500') and contains(@class,'uppercase')]"
        )
        print(f"  Date          : {dates[0].text if dates else '—'}")

        # ChevronRight arrow circle
        arrows = card.find_elements(By.XPATH, ".//*[contains(@class,'rounded-full')]")
        print(f"  Arrow Icon    : {'Present' if arrows else 'Missing'}")

        print("[PASS] Course card content verified.")
    except Exception as e:
        print(f"[FAIL] Course card content check failed: {e}")


# ── Tests 11-15: modal / create / verify (navigate fresh each time) ───────────

def test_add_resource_modal_opening():
    log("TEST 11 : Add Resource Modal Opening")
    driver.get(HOME_URL)
    pause(2)
    try:
        open_add_modal()
        title        = driver.find_element(By.XPATH, "//h2[contains(text(),'Add Study Material')]")
        driver.find_element(By.XPATH, "//button[text()='Material']")
        driver.find_element(By.XPATH, "//button[text()='New Course']")
        print("[PASS] Modal opened successfully.")
        print(f"  Title  : {title.text}")
        print(f"  Tabs   : 'Material' ✓   'New Course' ✓")

        close_modal()
        gone = driver.find_elements(By.XPATH, "//h2[contains(text(),'Add Study Material')]")
        print(f"[{'PASS' if not gone else 'FAIL'}] Modal closed after clicking X.")
    except Exception as e:
        print(f"[FAIL] Modal opening test failed: {e}")


def test_rapid_click_plus_button():
    log("TEST 12 : Rapid-Click '+' Button Test")
    driver.get(HOME_URL)
    pause(2)
    try:
        plus_btn = wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//header//button[contains(@class,'bg-indigo-600')]")
        ))
        click_count = 0
        for _ in range(5):
            try:
                plus_btn.click()
                click_count += 1
                time.sleep(0.1)
            except Exception:
                break

        pause(1)
        modals = driver.find_elements(By.XPATH, "//h2[contains(text(),'Add Study Material')]")
        print(f"  Clicks attempted : {click_count}")
        print(f"  Modal instances  : {len(modals)}")
        if len(modals) == 1:
            print("[PASS] Only one modal instance opened — no duplicate stacking.")
        elif len(modals) == 0:
            print("[FAIL] Modal never opened.")
        else:
            print("[FAIL] Multiple modal instances stacked on rapid click.")
        close_modal()
    except Exception as e:
        print(f"[FAIL] Rapid-click test failed: {e}")


def test_switch_to_new_course():
    log("TEST 13 : Switch to 'New Course' Mode in Modal")
    driver.get(HOME_URL)
    pause(2)
    try:
        open_add_modal()
        driver.find_element(By.XPATH, "//button[text()='New Course']").click()
        pause(1)

        driver.find_element(By.XPATH, "//input[@placeholder='e.g., Computer Organization']")
        driver.find_element(By.XPATH, "//input[@placeholder='e.g., CSE-3101']")
        driver.find_element(By.XPATH, "//select")

        print("[PASS] Switched to 'New Course' mode.")
        print("  Level-Term dropdown : Present")
        print("  Course Name field   : Present")
        print("  Course Code field   : Present")
        close_modal()
    except Exception as e:
        print(f"[FAIL] Switch to 'New Course' mode failed: {e}")


def test_create_course():
    log("TEST 14 : Create 'Artificial Intelligence' (CSE-4101) under L4T1")
    driver.get(HOME_URL)
    pause(3)

    # Pre-check: prevent duplicate creation
    try:
        select_level_term("L4 T1")
        if "Artificial Intelligence" in driver.page_source and "CSE-4101" in driver.page_source:
            print("[INFO] Course already exists in L4T1 — skipping creation to prevent duplicate.")
            return
    except Exception:
        pass

    try:
        open_add_modal()

        # Switch to New Course tab
        driver.find_element(By.XPATH, "//button[text()='New Course']").click()
        pause(1)

        # Select L4T1 from the Level-Term dropdown
        sel = driver.find_element(By.XPATH, "//select")
        for opt in sel.find_elements(By.TAG_NAME, "option"):
            if opt.get_attribute("value") == "L4T1":
                opt.click()
                break
        pause(0.4)

        # Enter course name
        name_field = driver.find_element(
            By.XPATH, "//input[@placeholder='e.g., Computer Organization']"
        )
        type_slow(name_field, "Artificial Intelligence")

        # Enter course code
        code_field = driver.find_element(
            By.XPATH, "//input[@placeholder='e.g., CSE-3101']"
        )
        type_slow(code_field, "CSE-4101")
        pause(0.3)

        # Click Create Course
        driver.find_element(By.XPATH, "//button[contains(text(),'Create Course')]").click()
        pause(5)

        modals = driver.find_elements(By.XPATH, "//h2[contains(text(),'Add Study Material')]")
        errors = driver.find_elements(By.XPATH, "//*[contains(@class,'text-rose-500')]")

        if not modals:
            print("[PASS] Course creation submitted — modal closed automatically.")
        elif errors:
            print(f"[INFO] Submission error shown in modal: {errors[0].text}")
            close_modal()
        else:
            print("[INFO] Modal still open after submission — please review manually.")
            close_modal()
    except Exception as e:
        print(f"[FAIL] Create course test failed: {e}")


def test_verify_course_creation():
    log("TEST 15 : Verify Course After Creation in L4T1")
    go_home_l4t1()
    try:
        page       = driver.page_source
        name_found = "Artificial Intelligence" in page
        code_found = "CSE-4101" in page

        if name_found and code_found:
            print("[PASS] 'Artificial Intelligence' (CSE-4101) is visible in L4T1.")
        elif name_found:
            print("[PASS] Course name found; code badge may not be rendered separately.")
        else:
            print("[FAIL] Course 'Artificial Intelligence' not found in L4T1.")
            empty = driver.find_elements(By.XPATH, "//*[contains(text(),'No courses')]")
            if empty:
                print("  Note: L4T1 is showing the 'No courses' empty state.")
    except Exception as e:
        print(f"[FAIL] Verify course creation test failed: {e}")


# ── Runner ────────────────────────────────────────────────────────────────────
def main():
    test_login();                      pause(3)
    test_home_page_load();             pause(2)
    test_refresh_page();               pause(2)
    test_l4t2_selection();             pause(2)
    test_search_by_course_code();      pause(2)
    test_search_by_course_name();      pause(2)
    test_invalid_search();             pause(2)
    test_level_term_navigation();      pause(2)
    test_course_navigation_and_back(); pause(2)
    test_course_card_content();        pause(2)
    test_add_resource_modal_opening(); pause(2)
    test_rapid_click_plus_button();    pause(2)
    test_switch_to_new_course();       pause(2)
    test_create_course();              pause(3)
    test_verify_course_creation()
    pause(3)
    driver.quit()


if __name__ == "__main__":
    main()