import pandas as pd
import time
from playwright.sync_api import sync_playwright

# Load CSV - force CNIC and Mobile to be read as strings to preserve leading zeros
df = pd.read_csv("donors.csv", dtype={"CNIC": str, "Mobile/Phone Number": str})

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)  # set True to hide browser
    context = browser.new_context()
    page = context.new_page()

    # Login first
    print("🔐 Logging in...")
    page.goto("https://cfrcapp2.amtechnology.info/Index?ReturnUrl=%2Fdashboard")
    
    # Fill login credentials
    page.fill('input[id="LoginData_UserName"]', "Didar karim")
    page.fill('input[id="LoginData_Password"]', "Didar@1234")
    
    # Click login button (adjust selector if needed)
    page.click('button[type="submit"], input[type="submit"]')
    
    # Wait for navigation after login
    page.wait_for_load_state("networkidle")
    print("✅ Logged in successfully")
    
    # Navigate to donor creation page
    page.goto("https://cfrcapp2.amtechnology.info/dashboard/createdonor")
    page.wait_for_load_state("networkidle")
    
    print("📝 Waiting for form to load...")

    # Wait for dynamic form container with longer timeout
    page.wait_for_selector("#donorFormContainer", timeout=5000)
    page.wait_for_selector('input[name="FirstName"]', timeout=5000)
    
    print("✅ Form loaded successfully")

    for i, row in df.iterrows():
        try:
            # ---- DROPDOWNS ----
            page.select_option('select[name="Type"]', label=row["Type"])
            page.select_option('select[name="Title"]', label=row["Jamati Title"])

            # ---- TEXT INPUTS ----
            page.fill('input[name="FirstName"]', str(row["Name"]))
            page.fill('input[name="MiddleName"]', str(row["Father/Husband Name"]))
            page.fill('input[name="LastName"]', str(row["Sur Name"]))

            # ---- GENDER ----
            page.select_option('select[name="Gender"]', label=row["Gender"])

            # ---- DATE OF BIRTH ----
            page.select_option('select[name="Year"]', label=str(row["Year"]))
            page.select_option('select[name="Month"]', label=row["Month"])
            page.select_option('select[name="Day"]', label=str(row["Day"]))

            # ---- MARITAL STATUS ----
            page.select_option(
                'select[name="MaritalStatus"]',
                label=row["Marital status"]
            )

            # ---- ADDRESS ----
            page.fill('textarea[name="Address"], input[name="Address"]', row["Address"])

            # ---- NATIONALITY ----
            page.select_option('select[name="Nationality"]', label=row["Nationality"])

            # ---- CNIC ----
            page.fill('input[name="CNIC"]', str(row["CNIC"]))

            # ---- EMAIL ----
            page.fill('input[name="Email"]', row["Email"])

            # ---- MOBILE ----
            page.fill(
                'input[name="MobileNumber"]',
                str(row["Mobile/Phone Number"])
            )

            # ---- QUALIFICATION ----
            page.select_option(
                'select[name="Qualification"]',
                label=row["Qualification"]
            )

            # ---- OCCUPATION (text input with autocomplete) ----
            page.fill(
                'input[name="Occupation"]',
                str(row["Occupation"])
            )

            # ---- SAVE BUTTON ----
            page.click('button:has-text("Save")')

            # Wait for confirmation dialog to appear
            page.wait_for_selector('.swal2-confirm', timeout=5000)
            
            # Click "Yes, Save" button in the confirmation dialog
            page.click('button.swal2-confirm:has-text("Yes, Save")')
            
            # Wait for success dialog to appear
            page.wait_for_selector('.swal2-success', timeout=5000)
            
            # Click "OK" button in the success dialog
            page.click('button.swal2-confirm:has-text("OK")')
            
            print(f"✅ Confirmed and submitted donor {i + 1}")

            # Wait after submit for the dialog to close and form to reset
            page.wait_for_timeout(2000)

            # Wait for form to be ready again
            page.wait_for_selector('input[name="FirstName"]')

        except Exception as e:
            print(f"❌ Error on row {i + 1}: {e}")
            page.screenshot(path=f"error_row_{i + 1}.png")

    # browser.close()
