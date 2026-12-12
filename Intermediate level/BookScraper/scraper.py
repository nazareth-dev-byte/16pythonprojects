# Book Scraper (command line)
# Downloads pages from books.toscrape.com and pulls out each book's details.
# You can then view, search and filter the books, and see price statistics.
# Each book is a dictionary with five keys: "title" (text), "price" (a number), "rating" (a whole number from 1 to 5), "available" (text such as "In stock") and "url" (the full link).
# All books are saved to books.csv in this folder after each scrape.
# Made for the practice site only. Don't use it on real shops or social sites.

import requests
import csv
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import math

from soupsieve.css_types import Null

PAGE_URL = "https://books.toscrape.com/catalogue/page-{}.html"
DELAY_SECONDS = 1
CSV_FILE = "books.csv"
MAX_PAGES = 5
RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
CURRENCY = "£"

def fetch_page(url):
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        #print(response.text[:300])
        response.encoding = "utf-8"
        return response.text
        
    except requests.exceptions.RequestException as error:
        print("Could not download",type(error).__name__)
    return None
def clean_price(text):
    string = ""
    for char in text:
        if char.isdigit() or char == ".":
            string += char
    try:
        string = float(string)
        return string
    except ValueError:
        return None
def rating_to_number(card):
    rating = card.select_one("p.star-rating")
    if rating is None:
        return 0
    rating_class = (rating["class"])
    word = (rating["class"][1])
    return RATING_WORDS.get(word, 0)
def parse_book(card, page_url):
    link = card.select_one("h3 a")
    price_tag = card.select_one("p.price_color")
    if link is None or price_tag is None:
        return None
    title = link.get("title")
    price = clean_price(price_tag.get_text(strip=True))
    rating = rating_to_number(card)

    availability_tag = card.select_one("p.availability")
    if availability_tag is None:
        available = "Unknown"
    else:
        available = availability_tag.get_text(strip=True)


    url = urljoin(page_url, link.get("href"))

    if title is None or price is None:
        return None

    return {"title":title,
            "price":price,
            "rating":rating,
            "available":available,
            "url":url}
def parse_page(html, page_url):
    books = []
    soup = BeautifulSoup(html, "html.parser")

    cards = soup.select("article.product_pod")
    for card in cards:
        book = parse_book(card, page_url)

        if book is not None:
            books.append(book)
    return books
def scrape_books(pages):
    books = []
    for page in range(1, pages + 1):
        url = PAGE_URL.format(page)
        print(f"Scraping page {page}...")
        html  = fetch_page(url)
        if html is None:
            print(f"Page {page} failed.")
            break
        page_books = parse_page(html, url)
        books.extend(page_books)
        time.sleep(DELAY_SECONDS)
    return books
def save_csv(books):
    file_path = CSV_FILE
    with open(file = file_path, mode = "w", newline = "", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=["title", "price","rating","available","url"])
        writer.writeheader()
        writer.writerows(books)
def search_title(books, keyword):
    matches = []
    for book in books:
        if keyword.lower() in book["title"].lower():
            matches.append(book)
    return matches
def filter_books(books, max_price, min_rating):
    matches = []
    for book in books:
        if book["price"] <= max_price and book["rating"] >= min_rating:
            matches.append(book)
    return matches
def price_stats(books):
    if not books:
        return None
    cheapest = books[0]
    priciest = books[0]
    total = 0
    for book in books:
        if book["price"] < cheapest["price"]:
            cheapest = book
        if book["price"] > priciest["price"]:
            priciest = book
        total += book["price"]
    num_of_books = len(books)
    average = total / len(books)
    stats = {"cheapest":cheapest,
            "priciest":priciest,
            "average": average,
            "count": num_of_books}
    return stats
def ask_pages():
    while True:
        try:
            choice = int(input(f"How many pages to scrape (1-5)?: "))
        except ValueError:
            print("Error: Invalid input! Please enter a valid whole number")
            continue
        if choice < 1 or choice > MAX_PAGES:
            print("That number is not part of the options.")
            continue
        return choice
def ask_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
def ask_price():
    while True:
        try:
            price = float(input("What is the maximum price?: "))
        except ValueError:
            print("Error: Invalid input! Please enter a valid number")
            continue
        if math.isfinite(price) is False or price <= 0:
            print("The price must be finite and above zero.")
            continue
        return price
def ask_rating():
    while True:
        try:
            choice = int(input(f"Please enter your desired rating(from 1-5): "))
        except ValueError:
            print("Error: Invalid input! Please enter a valid whole number")
            continue
        if choice < 1 or choice > 5:
            print("Your rating cannot be outside 1 to 5.")
            continue
        return choice
def show_books(books):
    if not books:
        print("No books yet. Scrape some first.")
        return
    for number, book in enumerate(books, start=1):
        stars = "*" * book["rating"]
        print(f"{number}. {book['title']} | {CURRENCY}{book['price']:.2f} | {stars} | {book['available']}")
def show_stats(books):
    stats = price_stats(books)
    if stats is None:
        print("No books yet. Scrape some first.")
        return
    cheapest = stats["cheapest"]
    priciest = stats["priciest"]

    print("**********PRICE STATISTICS**********")
    print(f"Books: {stats['count']}")
    print(f"Cheapest: {cheapest['title']} ({CURRENCY}{cheapest['price']:.2f})")
    print(f"Most expensive: {priciest['title']} ({CURRENCY}{priciest['price']:.2f})")
    print(f"Average price: {CURRENCY}{stats['average']:.2f}")
    print("*************************************")



def main():
    books = []
    menu = {1: "Scrape books.",
            2: "View all books.",
            3: "Search by title.",
            4: "Filter by price and rating.",
            5: "Price statistics.",
            0: "Quit.",
            }

    while True:
        print("**********BOOK SCRAPER**********")
        for key, value in menu.items():
            print(f"{key}. {value}")
        print("*********************************")
        option = input("Select one: ").strip()

        if option == "1":
            pages = ask_pages()
            new_books = scrape_books(pages)
            if not new_books:
                print("Nothing was scraped.")
                continue
            books = new_books
            save_csv(books)
            print(f"Found {len(books)} books. Saved to {CSV_FILE}.")
        elif option == "2":
            if not books:
                print("No books yet. Scrape some first.")
                continue
            print("**********ALL BOOKS**********")
            show_books(books)
            print("*****************************")
        elif option == "3":
            if not books:
                print("No books yet. Scrape some first.")
                continue
            keyword = ask_text("Search for: ")
            results = search_title(books, keyword)
            if not results:
                print(f"No books match '{keyword}'.")
                continue
            print("**********RESULTS**********")
            show_books(results)
            print("***************************")
            print(f"{len(results)} books were found.")
        elif option == "4":
            if not books:
                print("No books yet. Scrape some first.")
                continue
            price = ask_price()
            rating = ask_rating()
            results = filter_books(books, price, rating)
            if not results:
                print("No books match those filters.")
                continue
            print("**********RESULTS**********")
            show_books(results)
            print("***************************")
            print(f"{len(results)} books were found.")
        elif option == "5":
            if not books:
                print("No books yet. Scrape some first.")
                continue
            show_stats(books)
        elif option == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()





"""if __name__ == "__main__":
    print("--- helper tests: type the bad inputs first, the good one last ---")
    print("ask_pages (try abc, 0, 9, then 2)  ->", ask_pages())
    print("ask_text (try Enter, spaces, then a word)  ->", ask_text("Search for: "))
    print("ask_price (try abc, -5, 0, nan, inf, then 25.5)  ->", ask_price())
    print("ask_rating (try 0, 6, 4.5, then 4)  ->", ask_rating())"""
"""def check(label, actual, expected):
        if actual == expected:
            print(f"PASS  {label}")
        else:
            print(f"FAIL  {label}: expected {expected}, got {actual}")

    def names(books):
        return [book["title"] for book in books]

    test = [
        {"title": "A Light in the Attic", "price": 30.0, "rating": 4, "available": "In stock", "url": "u1"},
        {"title": "Sapiens", "price": 12.0, "rating": 2, "available": "In stock", "url": "u2"},
        {"title": "Dune", "price": 45.0, "rating": 5, "available": "In stock", "url": "u3"},
    ]

    check("search LIGHT", names(search_title(test, "LIGHT")), ["A Light in the Attic"])
    check("search zzz", search_title(test, "zzz"), [])
    check("filter price<=30 rating>=4", names(filter_books(test, 30, 4)), ["A Light in the Attic"])
    check("filter nothing passes", filter_books(test, 5, 5), [])
    check("filter empty list", filter_books([], 30, 4), [])

    stats = price_stats(test)
    check("stats cheapest", stats["cheapest"]["title"], "Sapiens")
    check("stats priciest", stats["priciest"]["title"], "Dune")
    check("stats average", stats["average"], 29.0)
    check("stats count", stats["count"], 3)
    check("stats empty list", price_stats([]), None)

    one = price_stats([test[0]])
    check("stats one book", (one["cheapest"]["title"], one["priciest"]["title"], one["count"]),
          ("A Light in the Attic", "A Light in the Attic", 1))

    check("original list unchanged", len(test), 3)"""
"""with open("sample.html", "r", encoding="utf-8") as file:
    html = file.read()
    soup = BeautifulSoup(html, "html.parser")
    card = soup.select_one("article.product_pod")
    books = (scrape_books(2))
    saved = save_csv(books)"""
"""    print(len(books))
    print(books[0])
    print(books[-1])
"""
"""html = fetch_page(PAGE_URL.format(1))
    if html:
        #print(html[:300])
        text = html
        position = text.find("price_color")
        print(text[position:position + 40])
        file_path = "sample.html"
        with open(file = file_path, mode = "w", encoding = "utf-8") as file:
            file.write(html)
    else:
        print("Download failed.")
    print(clean_price("abc"))"""