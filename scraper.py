import re
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

BASE_URL = "https://books.toscrape.com/"

rating_map = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5
}

books_data = []

# SCRAPE FIRST 5 PAGES
for page in range(1,6):
    if page == 1:
        url = BASE_URL + "catalogue/page-1.html"
    else:
        url = BASE_URL + f"catalogue/page-{page}.html"
    print(f"Scraping Page {page}")

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"cannot open page {page}: {exc}")
        continue

    soup = BeautifulSoup(response.text, "html.parser")
    books = soup.find_all("article", class_="product_pod")

    for book in books:
        title = book.h3.a["title"]

        price = book.find("p", class_="price_color").text
        rating_text = book.find("p", class_="star-rating")["class"][1].lower()
        star_rating = rating_map.get(rating_text, None)

        availability = book.find("p", class_="instock availability").text.strip()

        relative_link = book.h3.a["href"]
        relative_link = relative_link.replace("../../", "")
        book_url = BASE_URL + "catalogue/" + relative_link

        try:
            book_response = requests.get(book_url, timeout=10)
            book_response.raise_for_status()
            book_soup = BeautifulSoup(book_response.text, "html.parser")

            breadcrumb = book_soup.select("ul.breadcrumb li a")

            if len(breadcrumb) >= 3:
                category = breadcrumb[2].text.strip()
            else:
                category = "Unknown"

        except requests.RequestException:
            category = "Unknown"

        books_data.append({
            "title": title,
            "price": price,
            "star_rating": star_rating,
            "availability": availability,
            "category": category
        })
        time.sleep(0.1)

print()
print("Books Scraped:", len(books_data)) 

df = pd.DataFrame(books_data)
print(df.head())

def clean_price(x):
    try:
        price_str = str(x)
        cleaned = re.sub(r"[^0-9.]+", "", price_str)
        return float(cleaned)
    except Exception:
        return None

if "price" in df.columns:
    df["price_gbp"] = df["price"].apply(clean_price)
else:
    df["price_gbp"] = None

if "star_rating" in df.columns:
    df["rating"] = df["star_rating"]
else:
    df["rating"] = None


def stock_status(text):
    return "In stock" in str(text)

if "availability" in df.columns:
    df["in_stock"] = df["availability"].apply(stock_status)
else:
    df["in_stock"] = False

median_price = df["price_gbp"].median()
median_rating = df["rating"].median()

df["price_gbp"] = df["price_gbp"].fillna(median_price)
df["rating"] = df["rating"].fillna(median_rating)

df.dropna(subset=["title", "category"], inplace=True)

GBR_TO_INR = 105.50
if "price_gbp" in df.columns:
    df["price_inr"] = (df["price_gbp"] * GBR_TO_INR).round(2)
else:
    df["price_inr"] = None

expected_columns = ["title", "price_gbp", "price_inr", "rating", "in_stock", "category"]
for col in expected_columns:
    if col not in df.columns:
        df[col] = None

df = df[["title",
        "price_gbp",
        "price_inr",
        "rating",
        "in_stock",
        "category"]]

print()
print(df.head())
print()
print(df.info())

df.to_csv(
    "books.csv",
    index=False
)

print()

print("books.csv created successfully.")
print("Total Books:", len(df))