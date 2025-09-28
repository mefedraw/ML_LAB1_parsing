import time
import pandas as pd
import os
from selenium import webdriver
from selenium_stealth import stealth
from bs4 import BeautifulSoup
from selenium.webdriver.chrome.options import Options
from auto import Auto


def init_webdriver():
    options = Options()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-infobars")
    options.add_argument("--start-maximized")
    options.add_argument("--disable-extensions")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/127.0.0.0 Safari/537.36"
    )

    driver = webdriver.Chrome(options=options)

    stealth(driver,
            languages=["en-US", "en"],
            vendor="Google Inc.",
            platform="Win32",
            webgl_vendor="Intel Inc.",
            renderer="Intel Iris OpenGL Engine",
            fix_hairline=True)

    return driver


first_run = True


def parse_car_card_page(driver, url) -> Auto:
    driver.get(url)
    time.sleep(0.1)
    global first_run
    if first_run:
        time.sleep(6)
        first_run = False
    main_page_html = BeautifulSoup(driver.page_source, "html.parser")
    container = main_page_html.find("div", class_="CardOfferBody")
    name = container.find("h1", class_="CardHead__title").text
    print(name)
    price = container.find("span", class_="OfferPriceCaption__price").text
    print(price)
    parameters = {}
    owning_card_fields = container.find_all(True, class_="CardInfoSummarySimpleRow-CY5TE")
    for i in range(1, len(owning_card_fields)):
        owning_card_title_elem = owning_card_fields[i].find(True, class_="CardInfoSummarySimpleRow__label-uJbU8")
        owning_card_value_elem = owning_card_fields[i].find(True, class_="CardInfoSummarySimpleRow__content-IIKcj")
        print(owning_card_title_elem.text, owning_card_value_elem.text)
        parameters[owning_card_title_elem.text] = owning_card_value_elem.text

    mileague, owner_number, yearly_fee, condition, pts, customs_status = (
        parameters.get("Пробег", None), parameters.get("Владельцы", None),
        parameters.get("Налог", None), parameters.get("Состояние"), parameters.get("ПТС", None),
        parameters.get("Таможня", None))

    release_date = container.find(True, class_="CardInfoSummarySimpleRow-CY5TE").find(True,
                                                                                      class_="Link_color_black").text
    print(release_date, mileague, owner_number, yearly_fee, condition, pts, customs_status)

    characteristics_card_title_elem = container.find_all(True, class_="CardInfoSummaryComplexRow__cellTitle-S_R1k")
    characteristics_card_value_elem = container.find_all(True, class_="CardInfoSummaryComplexRow__cellValue-Hka8p")
    for i in range(len(characteristics_card_title_elem)):
        parameters[characteristics_card_title_elem[i].text] = characteristics_card_value_elem[i].text
    complectation = parameters.get("Комплектация", None)
    print(complectation)
    engine = parameters.get("Двигатель", None)
    engine_parts = [p.strip() for p in engine.split(",")]
    print(engine_parts)
    engine_capacity = engine_parts[0]
    engine_power = engine_parts[1]
    engine_gas = engine_parts[2]
    transmission, drive, wheel_side, body, color = (
        parameters.get("Коробка", None), parameters.get("Привод", None), parameters.get("Руль", None),
        parameters.get("Кузов", None), parameters.get("Цвет", None))
    print(engine, transmission, drive, wheel_side, body, color)
    seller_description_elem = container.find("div", class_="CardDescription__textInner")
    seller_description = seller_description_elem.text.strip() if seller_description_elem else None
    print(seller_description)
    auto = Auto(
        name=name,
        price=price,
        release_date=release_date,
        mileage=mileague,
        owner_number=owner_number,
        fee_per_year=yearly_fee,
        condition=condition,
        PTS=pts,
        customs_status=customs_status,
        configuration=complectation,
        engine_capacity=engine_capacity,
        engine_power=engine_power,
        engine_gas=engine_gas,
        drive=drive,
        body=body,
        color=color,
        seller_description=seller_description,
        wheel_side=wheel_side
    )
    return auto


def save_auto_to_csv(auto, filename):
    data = {
        "name": auto.name,
        "price": auto.price,
        "release_date": auto.release_date,
        "mileage": auto.mileage,
        "owner_number": auto.owner_number,
        "fee_per_year": auto.fee_per_year,
        "condition": auto.condition,
        "PTS": auto.PTS,
        "customs_status": auto.customs_status,
        "configuration": auto.configuration,
        "engine_capacity": auto.engine_capacity,
        "engine_power": auto.engine_power,
        "engine_gas": auto.engine_gas,
        "drive": auto.auto_drive,
        "body": auto.auto_body,
        "color": auto.color,
        "wheel_side": getattr(auto, "wheel_side", None),
        "seller_description": auto.seller_description,
    }

    df = pd.DataFrame([data])
    if os.path.exists(filename):
        df.to_csv(filename, mode="a", header=False, index=False, encoding="utf-8-sig")


def collect_links(driver, base_url, output_file="urls.txt"):
    with open(output_file, "a", encoding="utf-8") as f:
        for page_num in range(1, 100):
            url = base_url + "/?page=" + str(page_num)
            driver.get(url)
            # enable to press vpn button on auto ru
            # if page_num == 1:
            #     time.sleep(7)

            page_html = BeautifulSoup(driver.page_source, "html.parser")
            container = page_html.find("div", class_="ListingCars__items")
            if not container:
                continue

            cars = container.find_all("div", class_="ListingCars__universalSnippetWrapper")
            for car in cars:
                car_info_card_ref = car.find("a", class_="OfferThumb")
                if car_info_card_ref and car_info_card_ref.get("href"):
                    f.write(car_info_card_ref["href"] + "\n")


if __name__ == "__main__":
    used_cars_base_url = "https://auto.ru/cars/used"
    driver = init_webdriver()
    # enable to collect links
    # collect_links(driver, used_cars_base_url)

    links_file_file_path = "urls.txt"
    auto_data_file_path = "auto_data.csv"

    with open(links_file_file_path, "r", encoding="utf-8") as f:
        for line in f:
            url = line.strip()
            try:
                parsed_auto = parse_car_card_page(driver, url)
                save_auto_to_csv(parsed_auto, auto_data_file_path)
                print(url, "sucessfully parsed")
            except Exception as e:
                print(f"Ошибка при обработке {url}: {e}")
