import json
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --- Configuration ---
TARGET_URL = "https://jobvision.ir/jobs/1424639/%D8%A7%D8%B3%D8%AA%D8%AE%D8%AF%D8%A7%D9%85-%DA%A9%D8%A7%D8%B1%D8%B4%D9%86%D8%A7%D8%B3-%D8%A7%D8%B1%D8%B4%D8%AF-%D9%87%D9%88%D8%B4-%D8%AA%D8%AC%D8%A7%D8%B1%DB%8C-bi?ReferrerJobPosition=14"
OUTPUT_FILENAME = r"E:\Projects\jobvision-crawler\single_job_test.json"

options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
# Optional: Add user-agent to ensure the page behaves exactly like a standard desktop browser
options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

driver = webdriver.Chrome(options=options)

try:
    print(f"Navigating directly to targeted job page...")
    driver.get(TARGET_URL)
    
    # 1. Extract Page Elements (Title & Company) for Verification
    print("Extracting header information...")
    try:
        # Give the page metadata a brief moment to stabilize
        WebDriverWait(driver, 8).until(EC.presence_of_element_located((By.TAG_BODY, "body")))
        page_title = driver.title
        print(f"--> Document Title: {page_title}")
    except Exception:
        print("--> Could not read page metadata.")

    # 2. Extract the Main Job Specification Panel
    print("\nWaiting for the Job Specification panel to render...")
    job_details_text = ""
    
    try:
        # Target the exact custom Angular element found in your layout copy
        spec_element = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, "app-job-specification, section.job-specification"))
        )
        job_details_text = spec_element.text.strip()
        print("✔ Successfully located and extracted text block from app-job-specification!")
        
    except Exception as e:
        print(f"❌ Primary container failed to load ({type(e).__name__}). Trying fallback container...")
        try:
            # Fallback to the overarching main description block wrapper
            fallback_element = driver.find_element(By.CSS_SELECTOR, "div.detail-main")
            job_details_text = fallback_element.text.strip()
            print("✔ Fallback container data extracted successfully.")
        except Exception:
            print("❌ Critical: All text panel extraction strategies failed.")

    # 3. Process and Output the Scraped Content
    if job_details_text:
        print("\n" + "="*40 + " EXTRACTED CONTENT PREVIEW " + "="*40)
        print(job_details_text[:1000]) # Prints the first 1000 characters to terminal
        print("="*107 + "\n")
        
        # Structure item into clean payload dict
        job_data_payload = {
            "source_url": TARGET_URL,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "extracted_content": job_details_text
        }
        
        # Save payload directly to your workspace folder
        try:
            with open(OUTPUT_FILENAME, "w", encoding="utf-8") as json_file:
                json.dump(job_data_payload, json_file, ensure_ascii=False, indent=4)
            print(f"✔ Clean text data logged safely to file: '{OUTPUT_FILENAME}'")
        except Exception as write_error:
            print(f"❌ Failed to commit text to disk: {write_error}")
    else:
        print("No structural text elements found. JSON file export bypassed.")

except Exception as main_error:
    print(f"\nAn error interrupted execution: {main_error}")

finally:
    print("\nClosing test session browser instance.")
    driver.quit()