import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options

chrome_options = Options()
chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")

driver = webdriver.Chrome(options=chrome_options)

def js_click(element):
    driver.execute_script("arguments[0].click();", element)

print("Starting repost remover...")

count = 0
while True:
    try:
        # Target the clickable button wrapping your icon ID
        yellow_repost_btn = driver.find_element(
            By.XPATH, "//*[@id='icon-element-repost']/span/svg/path[1] | //*[@id='icon-element-repost']"
        )
        
        # Click the button
        js_click(yellow_repost_btn)
        count += 1
        print(f"Successfully un-reposted video #{count}")
        time.sleep(1.5)

    except Exception as e:
        print("Yellow button not found on this video or already removed, moving to next...")

    # Scroll to next video using the down arrow key
    try:
        body = driver.find_element(By.TAG_NAME, "body")
        body.send_keys(Keys.ARROW_DOWN)
        time.sleep(2.5)
    except Exception:
        print("Reached end of list or loop stopped.")
        break

print("Task finished.")