from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import datetime as dt
import time
import random
import os
import json


def random_delay():
    time.sleep(random.uniform(2, 5))


class ncarParser:
    def __init__(self):
        self.url = 'https://www.encar.com/'
        firefox_options = Options()
        firefox_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/115.0')
        firefox_options.add_argument('--disable-blink-features=AutomationControlled')
        firefox_options.add_argument('--disable-extensions')
        firefox_options.add_argument('--disable-notifications')
        firefox_options.add_argument('--disable-popup-blocking')
        firefox_options.set_preference("network.http.referer.XOriginPolicy", 2)
        firefox_options.set_preference("network.http.referer.XOriginTrimmingPolicy", 2)
        self.driver = webdriver.Firefox(options=firefox_options)


    def get_categories(self):

        menu_lincs = set()
        self.driver.get(self.url)
        random_delay()
        menu = None
        try:
            menu = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, '#gnb')))
        except Exception as e:
            print(e)

        if menu:
            ul = menu.find_element(By.CSS_SELECTOR,'ul')
            menu_items = ul.find_elements(By.CSS_SELECTOR,'li')
            for item in menu_items:
                link = item.find_element(By.CSS_SELECTOR,'a')
                menu_lincs.add((link.get_attribute('title'), link.get_attribute('href')))
                print(link.get_attribute('title'), link.get_attribute('href'))

        return menu_lincs

    def get_sub_categories(self, link):

        sub_categories = set()
        self.driver.get(link)
        random_delay()
        snbmenuview = None
        try:
            snbmenuview = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, '#snbmenuview')))
        except Exception as e:
            print(e)

        if snbmenuview:
            menu_items = snbmenuview.find_elements(By.CSS_SELECTOR,'li')
            for item in menu_items:
                link = item.find_element(By.CSS_SELECTOR,'a')
                sub_categories.add((link.get_attribute('data-enlog-dt-eventname'), link.get_attribute('href')))
                print(link.get_attribute('data-enlog-dt-eventname'), link.get_attribute('href'))

        return sub_categories


    def get_data(self):

        db = {}
        categories = self.get_categories()

        for category in categories:
            db[category[0]] = {}
            self.driver.get(category[1])
            random_delay()
            sub_categories = self.get_sub_categories(category[1])
            for sub_category in sub_categories:
                group = db[category[0]][sub_category[0]] = []
                self.driver.get(sub_category[1])
                random_delay()
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                section_lists = self.driver.find_elements(By.CSS_SELECTOR,'.section.list')
                print(section_lists)
                for section_list in section_lists:
                    print(section_list)
                    ul = section_list.find_element(By.CSS_SELECTOR,'ul')
                    items = ul.find_elements(By.CSS_SELECTOR,'li')
                    for item in items:
                        car = {}
                        title = item.find_element(By.CSS_SELECTOR,'.cls')
                        car['title'] = title.find_element(By.CSS_SELECTOR,'strong').text
                        car['model'] = title.find_element(By.CSS_SELECTOR,'em').text
                        
                        detail = item.find_element(By.CSS_SELECTOR,'.detail')
                        car['year'] = detail.find_element(By.CSS_SELECTOR,'.yer').text
                        car['mileage'] = detail.find_element(By.CSS_SELECTOR,'.km').text
                        car['price'] = item.find_element(By.CSS_SELECTOR,'.prc').text
                        car['img'] = item.find_element(By.CSS_SELECTOR,'img').get_attribute('src')
                        group.append(car)
                        print(car)

        return db


if __name__ == '__main__':
    parser = ncarParser()
    db = parser.get_data()
    with open('ncar.json', 'w') as f:
        json.dump(db, f)




