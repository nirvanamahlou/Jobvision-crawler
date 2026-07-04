import json
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


TARGET_JOBS_COUNT = 70
MAX_PAGES = 8      
OUTPUT_FILENAME = r"E:\Projects\jobvision-crawler\job_applications.json"

options = webdriver.ChromeOptions()

options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

driver = webdriver.Chrome(options=options)
all_jobs_data = []

try:
    print("Opening the login page...")
    driver.get("https://account.jobvision.ir/Candidate")
    
    print("\n" + "="*60)
    print("NOTICE: Please enter your login credentials manually in the browser window.")
    print("="*60)
    input("--> After you successfully log in, press [ENTER] here to continue: ")
    print("Proceeding with extraction loop...\n")

    jobs_extracted = 0
    current_page = 1


    while jobs_extracted < TARGET_JOBS_COUNT and current_page <= MAX_PAGES:
        print(f"\n================ FETCHING PAGE {current_page} ================")
        requests_url = f"https://jobvision.ir/my-applications?page={current_page}&status=4&sortType=1" 
        driver.get(requests_url)
        
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[id^='application_card_']"))
            )
        except Exception:
            print(f"No job cards found or page {current_page} timed out loading. Ending extraction.")
            break

        cards = driver.find_elements(By.CSS_SELECTOR, "div[id^='application_card_']")
        print(f"Found {len(cards)} job cards on page {current_page}.")

        if not cards:
            break

        for index in range(len(cards)):
            if jobs_extracted >= TARGET_JOBS_COUNT:
                break

            print(f"\nProcessing card {index + 1} of {len(cards)}...")
            
            try:
              
                cards = driver.find_elements(By.CSS_SELECTOR, "div[id^='application_card_']")
                card = cards[index]

                
                title_span = None
                try:
                    title_span = card.find_element(By.CSS_SELECTOR, "span.font-weight-bold.text-black")
                    job_title = title_span.text.strip()
                except Exception:
                    job_title = "[Could not extract job title]"
                
               
                try:
                    company_element = card.find_element(By.CSS_SELECTOR, "span.text-secondary.font-weight-bold.cursor-pointer")
                    company_name = company_element.text.strip()
                except Exception:
                    company_name = "[Could not extract company name]"

                if not title_span:
                    print("   -> Skipping: Link element unavailable.")
                    continue

               
                main_window = driver.current_window_handle
                base_list_url = driver.current_url

               
                try:
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", title_span)
                    time.sleep(0.5)
                    driver.execute_script("arguments[0].click();", title_span)
                    time.sleep(1.5) 
                except Exception as click_error:
                    print(f"   -> Click failed ({type(click_error).__name__}). Skipping.")
                    continue


                if len(driver.window_handles) > 1:
                    print("   -> New tab detected. Switching window focus...")
                    new_tab = [window for window in driver.window_handles if window != main_window][0]
                    driver.switch_to.window(new_tab)
                

                job_requirements = ""
                try:

                    spec_element = WebDriverWait(driver, 10).until(
                        EC.visibility_of_element_located((By.CSS_SELECTOR, "app-job-specification, section.job-specification"))
                    )
                    job_requirements = spec_element.text.strip()
                    print("   ✔ Successfully extracted text block from app-job-specification!")
                except Exception:
                    print("   -> Primary container timeout. Attempting test model fallback...")
                    try:
                        fallback_elem = driver.find_element(By.CSS_SELECTOR, "div.detail-main")
                        job_requirements = fallback_elem.text.strip()
                        print("   ✔ Fallback container data extracted successfully.")
                    except Exception:
                        job_requirements = "[Critical: Text data panel could not be located by the scraper selectors]"
                        print("   ❌ Extraction failed for both target modules.")


                jobs_extracted += 1
                print(f"   Processed Entry [{jobs_extracted}/{TARGET_JOBS_COUNT}]")
                print(f"   Job Title: {job_title} | Company: {company_name}")
                print("-" * 50)

                
                all_jobs_data.append({
                    "id": jobs_extracted,
                    "job_title": job_title,
                    "company_name": company_name,
                    "details": job_requirements
                })


                if len(driver.window_handles) > 1:
                    driver.close() 
                    driver.switch_to.window(main_window)
                elif driver.current_url != base_list_url:
                    driver.back()
                    WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, "div[id^='application_card_']"))
                    )
                
                time.sleep(1.0) 

            except Exception as card_error:
                print(f"   ❌ Error at row reference {index + 1}: {type(card_error).__name__}")

                if driver.current_window_handle != main_window:
                    driver.close()
                    driver.switch_to.window(main_window)
                if "my-applications" not in driver.current_url:
                    driver.get(f"https://jobvision.ir/my-applications?page={current_page}&status=4&sortType=1")
                    time.sleep(2.5)
                continue
        
        current_page += 1

except Exception as main_error:
    print(f"\nA structural runtime script crash occurred: {main_error}")

finally:

    if all_jobs_data:
        print(f"\nPreparing dataset output write operations...")
        try:
            with open(OUTPUT_FILENAME, "w", encoding="utf-8") as json_file:
                json.dump(all_jobs_data, json_file, ensure_ascii=False, indent=4)
            print(f"✔ Clean text data logged safely to file system: '{OUTPUT_FILENAME}'")
            print(f"Total jobs committed to disk: {len(all_jobs_data)}")
        except Exception as write_error:
            print(f"❌ Failed to commit compiled text JSON data to disk: {write_error}")
    else:
        print("\nDataset runtime execution collection empty. File saving bypass sequence activated.")
        
    driver.quit()