import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

chrome_options = Options()
chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")

driver = webdriver.Chrome(options=chrome_options)
wait = WebDriverWait(driver, 5)

def js_click(element):
    driver.execute_script("arguments[0].click();", element)

print("Starting Facebook Web Messages cleaner...")

deleted_count = 0
archived_count = 0

while True:
    try:
        # 1. Target the first conversation row inside the left "Chats" sidebar
        first_chat = wait.until(
            EC.presence_of_element_located((
                By.XPATH, 
                "(//div[@aria-label='Chats' or @role='navigation']//div[@role='row' or @role='gridcell'][.//a[contains(@href, '/messages/')]])[1]"
            ))
        )
        
        # Hover over the chat row so the circular '...' button appears
        ActionChains(driver).move_to_element(first_chat).perform()
        time.sleep(0.6)

        # 2. Click the three-dots (...) button inside that first chat row
        more_btn = first_chat.find_element(
            By.XPATH, ".//div[@role='button' and (@aria-label='More' or @aria-label='Menu' or @aria-expanded)]"
        )
        js_click(more_btn)
        time.sleep(0.6)

        # 3. Check if "Delete chat" exists in the open menu (Direct Messages)
        delete_items = driver.find_elements(
            By.XPATH, "//div[@role='menuitem']//span[normalize-space()='Delete chat']"
        )

        if delete_items:
            # Click "Delete chat" in the dropdown menu
            js_click(delete_items[0])
            time.sleep(0.8)

            # 4. Click the blue "Delete chat" confirmation button (targets the last matching button on screen)
            confirm_btn = wait.until(
                EC.element_to_be_clickable((
                    By.XPATH, "(//div[@role='button' and (@aria-label='Delete chat' or .//span[normalize-space()='Delete chat'])])[last()]"
                ))
            )
            js_click(confirm_btn)

            deleted_count += 1
            print(f"Deleted chat #{deleted_count}")
            time.sleep(2.0)

        else:
            # Group chat fallback: click "Archive chat" so it clears from the #1 slot
            archive_btn = wait.until(
                EC.element_to_be_clickable((
                    By.XPATH, "//div[@role='menuitem']//span[normalize-space()='Archive chat']"
                ))
            )
            js_click(archive_btn)

            archived_count += 1
            print(f"Archived group chat #{archived_count}")
            time.sleep(1.5)

    except Exception as e:
        print(f"Stopped: Reached end of chats or encountered an unexpected layout. ({type(e).__name__})")
        break

print(f"Task finished. Deleted: {deleted_count} | Archived (groups): {archived_count}")