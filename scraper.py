import queue
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select

from time import sleep

from utils.links import WFM_LOGIN_URL, WFM_SCHEDULE_URL, MYHR_LOGIN_URL, MYHR_SCHEDULE_URL, MAX_LOGIN_ATTEMPTS
from utils.logger import Logger
from utils.daytypes import Day, DayOperation, DayTypes, create_day
from utils.misc import get_last_day_of_month
from utils.shift import Shift

year = 2025 # TODO: current year
month = 12 # TODO: current month

def scrape_from_wfm(username: str, password: str, logger: Logger, return_queue: queue.SimpleQueue[Day]) -> None:
    logger.log('Starting to scrape WFM...')

    driver = webdriver.Chrome()
    driver.get(WFM_LOGIN_URL)

    login_attempt_counter = 0

    while 'Bejelentkezés' in driver.title and login_attempt_counter < MAX_LOGIN_ATTEMPTS:
        logger.log('Trying to log in...')
        username_input = driver.find_element(By.ID, 'id_username')
        username_input.clear()
        username_input.send_keys(username)

        password_input = driver.find_element(By.ID, 'id_password')
        password_input.send_keys(password)

        login_button = driver.find_element(By.ID, 'dijit_form_Button_0')
        login_button.click()
        login_attempt_counter += 1

        sleep(1)

    if login_attempt_counter == MAX_LOGIN_ATTEMPTS:
        logger.log('Failed to log in! Check your WFM username and password.', ["error"])
        driver.quit()
        return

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
        shifts: list[Shift] = []

        if 'Munkanap' in td.text:
            for div in td.find_elements(By.TAG_NAME, 'div'):
                span = div.find_element(By.TAG_NAME, 'span')
                hours = span.text.split(' ')[0].split('–')
                
                shifts.append(Shift(hours[0], hours[1]))

            logger.log(f'Worked on {day} between {", ".join([str(shift) for shift in shifts])}.')
            return_queue.put(create_day(type=DayTypes.WORKDAY, day=day, shifts=shifts))
            continue

        if 'Pihenőnap' in td.text:
            logger.log(f'Rested on {day}.')
            return_queue.put(create_day(type=DayTypes.RESTDAY, day=day, shifts=None))
            continue

        if 'Betegszabadság' in td.text:
            logger.log(f'Sick on {day}.')
            # TODO: sickdays
            continue

    driver.quit()

def copy_to_myhr(username: str, password: str, logger: Logger, data_queue: queue.SimpleQueue[Day]) -> None:
    logger.log('Starting to copy to MyHR...')

    driver = webdriver.Chrome()
    driver.get(MYHR_LOGIN_URL)

    login_attempt_counter = 0

    while ('Bejelentkezés' in driver.title or 'Log in' in driver.title) and login_attempt_counter < MAX_LOGIN_ATTEMPTS:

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

    if login_attempt_counter == MAX_LOGIN_ATTEMPTS:
        logger.log('Failed to log in! Check your MyHR username and password.', ["error"])
        driver.quit()
        return
    
    logger.log('Logged in successfully!')
    driver.get(MYHR_SCHEDULE_URL)

    month_table = driver.find_element(By.ID, 'MainContent_grdJelenlet')
    month_trs = month_table.find_elements(By.TAG_NAME, 'tr')
    current_month_tds = month_trs[-1].find_elements(By.TAG_NAME, 'td')
    current_month_link = current_month_tds[0].find_element(By.TAG_NAME, 'a')
    current_month_link.click()

    last_day = get_last_day_of_month(year, month)

    for i in range(1, last_day + 1, 1):
        sleep(1)

        attendance_table = driver.find_element(By.ID, 'MainContent_grdMido')
        attendance_trs = attendance_table.find_elements(By.TAG_NAME, 'tr')
        attendance_day_tds = attendance_trs[i].find_elements(By.TAG_NAME, 'td')
        attendance_add_btn = attendance_day_tds[0].find_element(By.TAG_NAME, 'a')
        attendance_rem_btn = attendance_day_tds[1].find_element(By.TAG_NAME, 'a')

        ActionChains(driver).scroll_by_amount(0, 30).perform()

        day = data_queue.get()

        match day.get_operation():
            case DayOperation.ADD:
                attendance_add_btn.click()

                sleep(1)

                day_start_input = driver.find_element(By.ID, 'MainContent_AltEdit_txtMiKezd')
                day_start_input.send_keys(day.get_start())

                day_end_input = driver.find_element(By.ID, 'MainContent_AltEdit_txtMiVege')
                day_end_input.send_keys(day.get_end())

                break_input = Select(driver.find_element(By.ID, 'MainContent_AltEdit_ddlSzunet'))
                break_input.select_by_value(day.get_break_in_mins())

                note_input = driver.find_element(By.ID, 'MainContent_AltEdit_txtKorrMegj')
                note_input.send_keys(day.get_notes())

                submit_btn = driver.find_element(By.ID, 'MainContent_AltEdit_BtnOk')

                sleep(1)

                submit_btn.click()


            case DayOperation.REMOVE:
                #attendance_rem_btn.click()
                pass

    sleep(20)