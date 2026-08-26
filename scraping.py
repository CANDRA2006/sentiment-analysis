"""
scraping.py
Mengambil data review aplikasi Tokopedia dari Google PlayStore
menggunakan library google-play-scraper.

"""

import time
import pandas as pd
from tqdm import tqdm
from google_play_scraper import Sort, reviews

APP_ID = "com.tokopedia.tkpd"  
TARGET_TOTAL = 15000            
BATCH_SIZE = 200
LANG = "id"
COUNTRY = "id"
OUTPUT_PATH = "dataset/tokopedia_reviews_raw.csv"


def scrape_reviews():
    all_reviews = []
    continuation_token = None

    with tqdm(total=TARGET_TOTAL, desc="Scraping Tokopedia reviews") as pbar:
        while len(all_reviews) < TARGET_TOTAL:
            result, continuation_token = reviews(
                APP_ID,
                lang=LANG,
                country=COUNTRY,
                sort=Sort.NEWEST,
                count=BATCH_SIZE,
                continuation_token=continuation_token,
            )

            if not result:
                break

            all_reviews.extend(result)
            pbar.update(len(result))

            # Menghindari rate limit
            time.sleep(1)

            if continuation_token is None:
                break

    df = pd.DataFrame(all_reviews)
    df = df[[
        "reviewId", "userName", "content", "score",
        "thumbsUpCount", "reviewCreatedVersion", "at"
    ]]
    df.rename(columns={"content": "text", "score": "rating"}, inplace=True)
    df.drop_duplicates(subset="text", inplace=True)
    df.dropna(subset=["text"], inplace=True)

    df.to_csv(OUTPUT_PATH, index=False)
    print(f"\nSelesai. Total review tersimpan: {len(df)} -> {OUTPUT_PATH}")


if __name__ == "__main__":
    scrape_reviews()
