import requests
import pandas as pd 
import selenium 
import time 
from bs4 import BeautifulSoup

B_url= "https://books.toscrape.com/catalogue/"
S_url="https://books.toscrape.com/catalogue/page-1.html"
RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}

def get_html(url):
    res=requests.get(url)
    return res.text

def get_data(html):
    soup = BeautifulSoup(html, 'html.parser')
    books=[]
    for article in soup.select("article.product_pod"):
        title  = article.h3.a["title"]
        price  = article.select_one("p.price_color").text.strip()
        rating = RATING_MAP.get(article.p["class"][1], 0)
        avail  = article.select_one("p.availability").text.strip()

        books.append({
            "title":        title,
            "price":        price,
            "rating_stars": rating,
            "availability": avail,
        })
    
    return books
def get_next_page_url(html):
    soup = BeautifulSoup(html, "html.parser")
    next_btn = soup.select_one("li.next a")

    if next_btn:
        return B_url + next_btn["href"]
    return None
    # ─── FUNCTION 3: Get the next page URL ────────────────────
def get_next_page_url(html):
    soup = BeautifulSoup(html, "html.parser")
    next_btn = soup.select_one("li.next a")

    if next_btn:
        return B_url + next_btn["href"]
    return None


# ─── FUNCTION 4: Loop through all pages ───────────────────
def scrape_all_pages():
    all_books = []
    url = S_url
    page_num = 1

    while url:
        print(f"Scraping page {page_num}...")

        html = get_html(url)
        books = get_data(html)
        all_books.extend(books)

        url = get_next_page_url(html)
        page_num += 1

        time.sleep(0.5)  # Be polite to the server

    print(f"\nDone! Found {len(all_books)} books total.")
    return all_books


# ─── FUNCTION 5: Save results to CSV ──────────────────────
def save_to_csv(books, filename="books.csv"):
    df = pd.DataFrame(books)
    df["price_gbp"] = df["price"].str.replace("[^0-9.]", "", regex=True).astype(float)
    df.sort_values("rating_stars", ascending=False, inplace=True)
    df.to_csv(filename, index=False)
    print(f"Saved to '{filename}'")


# ─── MAIN: Run everything in order ────────────────────────
def main():
    books = scrape_all_pages()
    save_to_csv(books)

if __name__ == "__main__":
    main()