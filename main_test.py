import subprocess
import sys
import time

# ── Expected test file names (must be in the same folder as this file) ────────
TEST_SUITES = [
    ("Register Page Tests", "register_test.py"),
    ("Login Page Tests",    "login_test.py"),
    ("Home Page Tests",     "home_page_test.py"),
]

# ── Helpers ───────────────────────────────────────────────────────────────────
def banner(text, char="█", width=62):
    print("\n" + char * width)
    print(f"  {text}")
    print(char * width)

def divider(width=62):
    print("─" * width)

# ── Runner ────────────────────────────────────────────────────────────────────
def run_suite(label, filepath):
    """Run a single test file as a subprocess and stream its output live."""
    banner(f"▶  SUITE  :  {label}")
    print(f"   File   :  {filepath}")
    divider()

    start  = time.time()
    result = subprocess.run(
        [sys.executable, filepath],
        text=True
    )
    elapsed = time.time() - start

    divider()
    status = "✓  COMPLETED" if result.returncode == 0 else "✗  EXITED WITH ERROR"
    print(f"   {status}  —  {label}  ({elapsed:.1f}s)")
    return result.returncode


def main():
    banner("  STUDYMET  —  FULL AUTOMATED TEST SUITE", char="=")
    print("   Execution order:")
    for i, (label, filepath) in enumerate(TEST_SUITES, 1):
        print(f"     {i}. {label}  →  {filepath}")
    print("=" * 62)

    overall_start = time.time()
    results       = []

    for label, filepath in TEST_SUITES:
        code = run_suite(label, filepath)
        results.append((label, code))

        # Brief cooldown between suites so Chrome has time to fully close
        if (label, filepath) != TEST_SUITES[-1]:
            print(f"\n   Waiting 2 s before next suite...")
            time.sleep(2)

    # ── Final summary ─────────────────────────────────────────────────────────
    total = time.time() - overall_start
    banner("  SUMMARY", char="=")
    all_passed = True
    for label, code in results:
        icon   = "✓  PASS" if code == 0 else "✗  FAIL"
        all_passed = all_passed and (code == 0)
        print(f"   {icon}   {label}")

    print()
    divider()
    overall_icon = "✓  ALL SUITES PASSED" if all_passed else "✗  SOME SUITES FAILED"
    print(f"   {overall_icon}")
    print(f"   Total time : {total:.1f}s")
    print("=" * 62 + "\n")


if __name__ == "__main__":
    main()