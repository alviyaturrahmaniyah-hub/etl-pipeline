import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime

BASE_URL = "https://fashion-studio.dicoding.dev"

def parse_product(card):
    try:
        title = card.select_one(".product-title")
        price = card.select_one(".price")
        details = card.select(".product-details p")

        title = title.text.strip() if title else None
        price = price.text.strip() if price else None

        rating = None
        colors = None
        size = None
        gender = None

        for d in details:
            text = d.text.strip()

            if "Rating" in text:
                rating = text.split(":")[-1].split("/")[0].strip()

            elif "Colors" in text:
                colors = text.replace("Colors", "").strip()

            elif "Size" in text:
                size = text.replace("Size:", "").strip()

            elif "Gender" in text:
                gender = text.replace("Gender:", "").strip()

        return {
            "Title": title,
            "Price": price,
            "Rating": rating,
            "Colors": colors,
            "Size": size,
            "Gender": gender,
            "timestamp": datetime.now()
        }

    except Exception:
        return None


def extract_data():
    all_data = []

    for page in range(1, 51):
        url = BASE_URL if page == 1 else f"{BASE_URL}/page{page}"
        print(f"Scraping: {url}")

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            cards = soup.select(".collection-card")

            for card in cards:
                data = parse_product(card)
                if data:
                    all_data.append(data)

        except requests.exceptions.RequestException:
            continue
        except Exception:
            continue

    df = pd.DataFrame(all_data)
    print(f"Total data: {len(df)}")

    return df