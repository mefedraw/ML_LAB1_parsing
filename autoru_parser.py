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
    main_page_html = load_page(driver, url)
    container = main_page_html.find("div", class_="CardOfferBody")

    name, price = parse_basic_info(container)
    owning_info = parse_owning_info(container)
    characteristics = parse_characteristics(container)

    release_date = owning_info.get("Год выпуска")
    mileague = owning_info.get("Пробег")
    owner_number = owning_info.get("Владельцы")
    yearly_fee = owning_info.get("Налог")
    condition = owning_info.get("Состояние")
    pts = owning_info.get("ПТС")
    customs_status = owning_info.get("Таможня")

    complectation = characteristics.get("Комплектация")
    engine = characteristics.get("Двигатель")
    transmission = characteristics.get("Коробка")
    drive = characteristics.get("Привод")
    wheel_side = characteristics.get("Руль")
    body = characteristics.get("Кузов")
    color = characteristics.get("Цвет")

    engine_capacity, engine_power, engine_gas = parse_engine_info(engine)
    seller_description = parse_description(container)

    return Auto(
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


def parse_owning_info(container):
    parameters = {}

    owning_card_fields = container.find_all(True, class_="CardInfoSummarySimpleRow-CY5TE")
    for field in owning_card_fields:
        title_elem = field.find(True, class_="CardInfoSummarySimpleRow__label-uJbU8")
        value_elem = field.find(True, class_="CardInfoSummarySimpleRow__content-IIKcj")
        if title_elem and value_elem:
            parameters[title_elem.text.strip()] = value_elem.text.strip()

    release_date_elem = container.find(True, class_="CardInfoSummarySimpleRow-CY5TE")
    release_date = release_date_elem.find(True, class_="Link_color_black").text.strip() if release_date_elem else None
    if release_date:
        parameters["Год выпуска"] = release_date

    return parameters


def parse_characteristics(container):
    parameters = {}
    titles = container.find_all(True, class_="CardInfoSummaryComplexRow__cellTitle-S_R1k")
    values = container.find_all(True, class_="CardInfoSummaryComplexRow__cellValue-Hka8p")

    for title_elem, value_elem in zip(titles, values):
        parameters[title_elem.text.strip()] = value_elem.text.strip()

    return parameters


def parse_engine_info(engine_text):
    if not engine_text:
        return None, None, None

    parts = [p.strip() for p in engine_text.split(",")]
    capacity = parts[0] if len(parts) > 0 else None
    power = parts[1] if len(parts) > 1 else None
    gas = parts[2] if len(parts) > 2 else None
    return capacity, power, gas


def parse_description(container):
    elem = container.find("div", class_="CardDescription__textInner")
    return elem.text.strip() if elem else None


def parse_basic_info(container):
    name_elem = container.find("h1", class_="CardHead__title")
    price_elem = container.find("span", class_="OfferPriceCaption__price")
    name = name_elem.text.strip() if name_elem else None
    price = price_elem.text.strip() if price_elem else None
    return name, price


def load_page(driver, url):
    global first_run
    driver.get(url)
    if first_run:
        time.sleep(6)
        first_run = False
    time.sleep(0.1)
    return BeautifulSoup(driver.page_source, "html.parser")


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


def process_links(links_file_file_path):
    with open(links_file_file_path, "r", encoding="utf-8") as f:
        for line in f:
            url = line.strip()
            try:
                parsed_auto = parse_car_card_page(driver, url)
                save_auto_to_csv(parsed_auto, auto_data_file_path)
                print(url, "sucessfully parsed")
            except Exception as e:
                print(f"error while proccessing {url}: {e}")


if __name__ == "__main__":
    used_cars_base_url = "https://auto.ru/cars/used"
    driver = init_webdriver()
    # enable to collect links
    # collect_links(driver, used_cars_base_url)

    links_file_file_path = "test.txt"
    auto_data_file_path = "auto_data.csv"

    # enable to parse links info
    process_links(links_file_file_path)
