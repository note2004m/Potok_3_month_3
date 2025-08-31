from bs4 import BeautifulSoup
import requests

def parsing_kupi():
    base_url = "https://sushi-time.kg/product-category/set/"
    response = requests.get(base_url)
    soup = BeautifulSoup(response.text, 'lxml')

    names = soup.find_all('h3', class_="woocommerce-loop-product__title")
    prices = soup.find_all('span', class_="woocommerce-Price-amount amount")
    images = soup.find_all('div', class_="product-image")

    for name, price, image_block in zip(names, prices, images):
        img_tag = image_block.find('img')
        if img_tag:
            img_url = img_tag.get('src')
            # if img_url.startswith('/'):
            #     img_url = base_url + img_url

            print(f"{name.text.strip()} - {price.text.strip()} - {img_url}")

parsing_kupi()