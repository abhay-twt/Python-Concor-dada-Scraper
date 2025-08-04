# import time
# from selenium import webdriver
# from selenium.webdriver.common.by import By
# from selenium.webdriver.chrome.options import Options
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from bs4 import BeautifulSoup

# def fetch_status(container_numbers):
#     opts = Options()
#     opts.add_argument('--headless')
#     opts.add_argument('--no-sandbox')
#     opts.add_argument('--disable-dev-shm-usage')
#     opts.add_argument('--window-size=1024,768')
#     driver = webdriver.Chrome(options=opts)
#     wait = WebDriverWait(driver, 10)

#     results = []

#     for no in container_numbers:
#         driver.get("https://www.concorindia.co.in/track-n-trace")
#         wait.until(EC.presence_of_element_located((By.ID, "ctnNo")))
#         inp = driver.find_element(By.ID, "ctnNo")
#         inp.clear()
#         inp.send_keys(no)
#         btn = driver.find_element(By.CSS_SELECTOR, "button[title='Search']")
#         driver.execute_script("arguments[0].click();", btn)

#         try:
#             wait.until(EC.presence_of_element_located((By.XPATH, "//h4[contains(text(),'International Container Status')]")))
#         except:
#             results.append({"Container No.": no, "Status Time": "No Data Found"})
#             continue

#         soup = BeautifulSoup(driver.page_source, 'html.parser')
#         section = soup.select_one("div.row.px-2")
#         if not section:
#             results.append({"Container No.": no, "Status Time": "No Data Found"})
#             continue

#         p = section.find("p")
#         if not p:
#             results.append({"Container No.": no, "Status Time": "No Data Found"})
#             continue

#         txt = p.get_text(" ", strip=True)
#         no_txt = txt.split("container number :")[-1].split()[0]
#         ts_txt = txt.split("Status as on")[-1].strip("() ")

#         data = {
#             "Container No.": no_txt,
#             "Status Time": ts_txt,
#             "Container Type": "",
#             "Container Size": "",
#             "Shipping Line": "",
#             "Latest Update": "",
#             "Train Number": "",
#             "Originating Station": "",
#             "Destination Station": "",
#             "Departure Date & Time": "",
#             "Wagon Number": "",
#             "Last Reported Station": ""
#         }

#         for item in section.select(".container-item"):
#             title = item.select_one(".container-title").get_text(strip=True)
#             val = item.select_one(".container-desc").get_text(" ", strip=True)
#             data[title] = val

#         results.append(data)

#     driver.quit()
#     return results

from concurrent.futures import ThreadPoolExecutor
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup

def setup_driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    return webdriver.Chrome(options=options)

def fetch_single(no):
    driver = setup_driver()
    wait = WebDriverWait(driver, 10)
    try:
        driver.get("https://www.concorindia.co.in/track-n-trace")
        wait.until(EC.presence_of_element_located((By.ID, "ctnNo")))

        inp = driver.find_element(By.ID, "ctnNo")
        inp.clear()
        inp.send_keys(no)
        btn = driver.find_element(By.CSS_SELECTOR, "button[title='Search']")
        driver.execute_script("arguments[0].click();", btn)

        wait.until(EC.presence_of_element_located((By.XPATH, "//h4[contains(text(),'International Container Status')]")))

        soup = BeautifulSoup(driver.page_source, 'html.parser')
        section = soup.select_one("div.row.px-2")
        if not section:
            return {"Container No.": no, "Status Time": "No Data Found"}

        p = section.find("p")
        if not p:
            return {"Container No.": no, "Status Time": "No Data Found"}

        txt = p.get_text(" ", strip=True)
        no_txt = txt.split("container number :")[-1].split()[0]
        ts_txt = txt.split("Status as on")[-1].strip("() ")

        data = {
            "Container No.": no_txt,
            "Status Time": ts_txt,
            "Container Type": "",
            "Container Size": "",
            "Shipping Line": "",
            "Latest Update": "",
            "Train Number": "",
            "Originating Station": "",
            "Destination Station": "",
            "Departure Date & Time": "",
            "Wagon Number": "",
            "Last Reported Station": ""
        }

        for item in section.select(".container-item"):
            title = item.select_one(".container-title").get_text(strip=True)
            val = item.select_one(".container-desc").get_text(" ", strip=True)
            data[title] = val

        return data

    except:
        return {"Container No.": no, "Status Time": "No Data Found"}
    finally:
        driver.quit()


def fetch_status(container_numbers):
    results = []
    with ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(fetch_single, container_numbers))
    return results
