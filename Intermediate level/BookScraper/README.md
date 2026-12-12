# Book Scraper (CLI)

A command-line program that downloads book listings from the practice site [books.toscrape.com](https://books.toscrape.com), pulls out each book's details, and lets you view, search, filter and summarise them. The results are saved to a CSV file.

> Built for the practice site only. books.toscrape.com is a sandbox made for learning to scrape. Don't point this at real shops or social sites without checking their `robots.txt` and terms of service first.

## Features

- Scrapes 1 to 5 pages (20 books per page)
- Extracts the title, price, rating (1 to 5), availability and link of every book
- Saves everything to `books.csv` after each scrape
- View all books, search by title, or filter by maximum price and minimum rating
- Price statistics: number of books, cheapest, most expensive and average price
- Waits one second between requests, to be polite to the server
- Network errors and bad input show a message instead of crashing

## Requirements

- Python 3
- `requests` and `beautifulsoup4`

```
pip install requests beautifulsoup4
```

## How to run

From the project folder:

```
python scraper.py
```

## Menu

| Option | What it does |
|---|---|
| 1 | Scrape books (asks how many pages, 1 to 5) |
| 2 | View all books |
| 3 | Search by title (not case sensitive, partial words work) |
| 4 | Filter by maximum price and minimum rating |
| 5 | Price statistics |
| 0 | Quit |

Options 2 to 5 need books, so scrape first with option 1.

## Example

```
**********BOOK SCRAPER**********
1. Scrape books.
2. View all books.
3. Search by title.
4. Filter by price and rating.
5. Price statistics.
0. Quit.
*********************************
Select one: 2
**********ALL BOOKS**********
1. A Light in the Attic | £51.77 | *** | In stock
2. Tipping the Velvet | £53.74 | * | In stock
3. Soumission | £50.10 | * | In stock
...
*****************************
```

## How it works

1. `fetch_page` downloads a page's HTML and reports network errors instead of crashing.
2. `parse_page` finds every book on the page, and `parse_book` pulls out the five details.
3. `clean_price` and `rating_to_number` turn `£51.77` into `51.77` and the star class `Three` into `3`.
4. `scrape_books` repeats this for each page, with a pause between requests. If a page fails, it stops and keeps the books gathered so far. If nothing was scraped, your previous list is kept.
5. `save_csv` writes the books to `books.csv`.
6. `search_title`, `filter_books` and `price_stats` work on the list in memory.

Each book is a dictionary with five keys: `title` (text), `price` (number), `rating` (whole number from 1 to 5), `available` (text such as "In stock") and `url` (the full link).

## Files

- `scraper.py`: the whole program
- `books.csv`: created when you scrape (not committed to git)

## Notes

- The books are stored in memory while the program runs. Option 2 shows them only after a scrape in the same session. The CSV is an export, and it isn't read back in.
- The CSV is saved with a UTF-8 byte order mark, so Excel can show the `£` sign correctly.
- This only works on pages whose content is in the raw HTML. Sites that load their data with JavaScript would need a different tool.