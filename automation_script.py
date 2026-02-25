import os
import time
import re
from playwright.sync_api import sync_playwright
from config import AUTH_FILE, BASE_URL, USER_IDENTIFIER, VIEWPORT_WIDTH, VIEWPORT_HEIGHT # Import from config

def get_inputs():
    print("--- SETUP ---")
    target_account = input("1. Target Account (Name or ID): ").strip()
    camp_input = input("2. Campaign IDs (comma separated): ").strip()
    ids = [x.strip() for x in camp_input.split(',') if x.strip()]
    if not ids:
        print("No IDs provided. Exiting.")
        exit()

    print("3. Enter Vendors to Add (comma separated, e.g. 'AnalyticsPro, MetricMinds')")
    vendor_input = input("   (Press Enter to skip adding vendors): ").strip()
    vendors = [v.strip() for v in vendor_input.split(',') if v.strip()]

    return target_account, ids, vendors


def handle_login(page, context):
    time.sleep(2)
    if "login" in page.url or "sso" in page.url or "authenticate" in page.url: # Generic login indicators
        print("\n--- AUTHENTICATION REQUIRED ---")
        try:
            # Wait for common elements that appear post-login
            page.wait_for_selector("nav, .navbar-header, [data-testid='main-navigation']", timeout=300000)
            context.storage_state(path=AUTH_FILE)
            print("Login successful and session saved.")
        except Exception as e:
            print(f"Authentication timed out or failed: {e}")
            pass # Continue, but subsequent actions might fail if not logged in


def smart_account_switch(page, target_account):
    print(f"\n--- ACCOUNT CHECK: '{target_account}' ---")
    try:
        # Locate the user menu or header that contains the USER_IDENTIFIER
        user_menu = page.locator("header a, .navbar-header, [data-testid='user-menu']").filter(has_text=USER_IDENTIFIER).first
        if user_menu.count() > 0:
            raw_text = user_menu.inner_text()
            if target_account.lower().strip() in " ".join(raw_text.split()).lower():
                print(f"   ✅ Already on account '{target_account}'.")
                return

        user_menu.click()
        # Find the seat/account switch option
        page.get_by_text("Account:", exact=False).click() # Or "Switch Account", "Manage Accounts"
        time.sleep(1.5) # Give the overlay/modal time to appear
        target_input = page.locator("input[type='text']:visible, input[role='combobox']:visible").last
        target_input.type(target_account, delay=50)
        page.keyboard.press("Enter")
        page.wait_for_load_state("domcontentloaded")
        time.sleep(3) # Give platform time to load after account switch
        print(f"   ✅ Switched to account '{target_account}'.")
    except Exception as e:
        print(f"⚠️ Auto-switch warning: {e}")
        print("   Please ensure you are on the correct account manually if the script encounters errors.")


def process_campaign(page, camp_id, vendors):
    """Returns True if successful, False otherwise"""
    target_url = f"{BASE_URL.split('/app/')[0]}/app/campaigns/{camp_id}/edit" # Dynamically build URL
    print(f"\nProcessing Campaign: {camp_id}...")

    try:
        page.goto(target_url, timeout=60000)
        # Assuming "Campaign Properties" is a common link
        props_link = page.get_by_role("link", name="Campaign Properties")
        props_link.wait_for(state="visible", timeout=30000)
        props_link.click()

        page.keyboard.press("End")
        time.sleep(1)

        # Updated targeted toggle logic (e.g., for "Enable Data Logs")
        logging_row = page.locator("div.row, .form-group").filter(has_text="Enable Data Logs").last
        if logging_row.count() > 0:
            is_on = logging_row.locator(".switch-on, .is-checked").count() > 0 # Example classes for "ON" state
            if not is_on:
                print("  -> Toggling ON Data Logs...")
                logging_row.locator(".switch-control, .toggle-switch, .custom-switch-input + label").first.click(force=True)
                time.sleep(1)
            else:
                print("  -> Data Logs already ON.")
        else:
            print("  [!] 'Enable Data Logs' label not found for this campaign.")

        # Vendor Logic
        vendor_input = page.get_by_role("textbox", name="Select Vendor").first # Assuming one such input
        if vendor_input.is_visible() and vendors:
            for vendor in vendors:
                print(f"  -> Attempting to add vendor: {vendor}")
                vendor_input.fill(vendor)
                time.sleep(2.5) # Give the dropdown a moment to populate
                dropdown_item = page.locator(".select-results-list, .dropdown-menu").get_by_text(vendor, exact=False).first
                if dropdown_item.is_visible():
                    dropdown_item.click()
                    print(f"     ✅ Added {vendor}.")
                else:
                    print(f"     [!] Could not find '{vendor}' in dropdown. Pressing Enter as fallback.")
                    page.keyboard.press("Enter")
                vendor_input.fill("")

        save_btn = page.get_by_role("button", name="Save")
        if save_btn.is_visible():
            save_btn.click(force=True)
            print(f"  ✅ Campaign {camp_id} saved.")
            page.wait_for_load_state("networkidle", timeout=10000)
            return True
        else:
            print(f"  [!] Save button not found for campaign {camp_id}.")
            return False

    except Exception as e:
        print(f"  [!] Error processing {camp_id}: {e}")
        return False


def run_agent():
    target_account, ids, vendors = get_inputs()
    failed_campaigns = []
    successful_count = 0

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(storage_state=AUTH_FILE if os.path.exists(AUTH_FILE) else None,
                                      viewport={"width": VIEWPORT_WIDTH, "height": VIEWPORT_HEIGHT})
        page = context.new_page()

        try:
            page.goto(BASE_URL)
            handle_login(page, context)
            smart_account_switch(page, target_account)

            for cid in ids:
                success = process_campaign(page, cid, vendors)
                if success:
                    successful_count += 1
                else:
                    failed_campaigns.append(cid)

            # --- SUMMARY REPORT ---
            print("\n" + "=" * 30)
            print("   EXECUTION SUMMARY")
            print("=" * 30)
            print(f"Total Campaigns: {len(ids)}")
            print(f"Successful:      {successful_count}")
            print(f"Failed:          {len(failed_campaigns)}")

            if failed_campaigns:
                print("\nList of Failed Campaign IDs:")
                for fcid in failed_campaigns:
                    print(f" ❌ {fcid}")
            print("=" * 30)

        finally:
            input("\nPress Enter to close browser...")
            browser.close()


if __name__ == "__main__":
    run_agent()
