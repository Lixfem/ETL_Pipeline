"""Web scraper for https://books.toscrape.com/"""

import logging
from typing import List, Dict, Any
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class WebExtractor:
    """Extract book data from books.toscrape.com"""

    def __init__(self, base_url: str = "https://books.toscrape.com/"):
        """
        Initialize web extractor.
        
        Args:
            base_url: Base URL of the website
        """
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        })

    def scrape_books(self, max_pages: int = None) -> List[Dict[str, Any]]:
        """
        Scrape books from the website.
        
        Args:
            max_pages: Maximum number of pages to scrape (None for all)
            
        Returns:
            List of book dictionaries
        """
        books = []
        page = 1
        
        try:
            while True:
                if max_pages and page > max_pages:
                    break
                
                url = f"{self.base_url}catalogue/page-{page}.html"
                logger.info(f"Scraping page {page}: {url}")
                
                response = self.session.get(url, timeout=10)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, "html.parser")
                book_elements = soup.find_all("article", class_="product_pod")
                
                if not book_elements:
                    logger.info(f"No more books found. Total pages: {page - 1}")
                    break
                
                for book_elem in book_elements:
                    try:
                        book = self._extract_book_data(book_elem)
                        books.append(book)
                    except Exception as e:
                        logger.warning(f"Error extracting book: {e}")
                        continue
                
                page += 1
                
        except requests.RequestException as e:
            logger.error(f"Request error: {e}")
            raise
        
        logger.info(f"Scraped total {len(books)} books")
        return books

    def _extract_book_data(self, element) -> Dict[str, Any]:
        """Extract book data from HTML element"""
        try:
            title = element.h3.a.get("title", "")
            link = element.h3.a.get("href", "")
            price = element.find("p", class_="price_color").text
            availability = element.find("p", class_="instock availability").text.strip()
            rating = element.find("p", class_="star-rating").get("class")[1]
            
            return {
                "title": title,
                "url": f"{self.base_url.rstrip('/')}/catalogue/{link}",
                "price": price,
                "availability": availability,
                "rating": rating,
                "scraped_at": datetime.utcnow().isoformat(),
                "source": "books_toscrape"
            }
        except Exception as e:
            logger.error(f"Error extracting book data: {e}")
            raise

    def to_json(self, books: List[Dict[str, Any]], filepath: str) -> None:
        """Save books to JSON file"""
        with open(filepath, "w") as f:
            json.dump(books, f, indent=2)
        logger.info(f"Saved {len(books)} books to {filepath}")


if __name__ == "__main__":
    # Testing
    logging.basicConfig(level=logging.INFO)
    extractor = WebExtractor()
    books = extractor.scrape_books(max_pages=2)
    print(f"Extracted {len(books)} books")
    for book in books[:3]:
        print(book)
