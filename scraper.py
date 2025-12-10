import queue
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By

from time import sleep

from utils.links import WFM_LOGIN_URL, WFM_SCHEDULE_URL, MYHR_LOGIN_URL, MYHR_SCHEDULE_URL, MYHR_MAX_LOGIN_ATTEMPTS
from utils.logger import Logger
from utils.workday import Workday
from utils.misc import get_last_day_of_month

year = 2025 # TODO: current year
month = 12 # TODO: current month

def scrape_from_wfm(username: str, password: str, logger: Logger, return_queue: queue.SimpleQueue[Workday]) -> None:
    logger.log('Starting to scrape WFM...')

    driver = webdriver.Chrome()
    driver.get(WFM_LOGIN_URL)

    logger.log('Trying to log in...')
    username_input = driver.find_element(By.ID, 'id_username')
    username_input.send_keys(username)

    password_input = driver.find_element(By.ID, 'id_password')
    password_input.send_keys(password)

    login_button = driver.find_element(By.ID, 'dijit_form_Button_0')
    login_button.click()

    sleep(1)

    if driver.title.__contains__('Bejelentkezés'):
        logger.log('Failed to log in! Check your WFM username and password.', ["error"])
        driver.quit()
        return
    else:
        logger.log('Logged in successfully!')

    last_day = get_last_day_of_month(year, month)
    logger.log('Navigating to your current schedule...')
    driver.get(WFM_SCHEDULE_URL + f'?start={year}-{month}-1&last={year}-{month}-{last_day}')

    table = driver.find_elements(By.TAG_NAME, 'table')[0]
    tds = table.find_elements(By.TAG_NAME, 'td')

    for td in tds:
        

        if len(td.text.strip()) == 0:
            # empty cell, not part of the month
            continue

        day = td.find_elements(By.TAG_NAME, 'strong')[0].text.split(' ')[1].removesuffix('.')

        if td.text.__contains__('Pihenőnap'):
            logger.log(f'Rested on {day}.')
            continue

        if td.text.__contains__('Betegszabadság'):
            logger.log(f'Sick on {day}.')
            # TODO: sickdays
            continue

        workhours: list[tuple[str, str]] = []

        for div in td.find_elements(By.TAG_NAME, 'div'):
            span = div.find_element(By.TAG_NAME, 'span')
            hours = span.text.split(' ')[0].split('–')
            
            workhours.append((hours[0], hours[1]))
        
        logger.log(f'Worked on {day}.')

        return_queue.put(Workday(day, workhours))

    driver.quit()

def copy_to_myhr(username: str, password: str, logger: Logger, data_queue: queue.SimpleQueue[Workday]) -> None:
    logger.log('Starting to copy to MyHR...')

    driver = webdriver.Chrome()
    driver.get(MYHR_LOGIN_URL)

    login_attempt_counter = 0

    while (driver.title.__contains__('Bejelentkezés') or driver.title.__contains__("Log in"))and login_attempt_counter < MYHR_MAX_LOGIN_ATTEMPTS:

        logger.log('Trying to log in...')
        username_input = driver.find_element(By.ID, 'MainContent_UserName')
        username_input.send_keys(username)

        password_input = driver.find_element(By.ID, 'MainContent_Password')
        password_input.send_keys(password)

        sleep(2)

        login_button = driver.find_element(By.ID, 'MainContent_btnLogIn')
        login_button.click()
        login_attempt_counter = login_attempt_counter + 1

        sleep(2)

        driver.get(MYHR_LOGIN_URL)

    if login_attempt_counter == MYHR_MAX_LOGIN_ATTEMPTS:
        logger.log('Failed to log in! Check your MyHR username and password.', ["error"])
        driver.quit()
        return

    logger.log('Logged in successfully!')

    driver.get(MYHR_SCHEDULE_URL)

    sleep(20)