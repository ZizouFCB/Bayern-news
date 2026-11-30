
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

PAGES = {
    "FC Bayern German homepage": "https://fcbayern.com/de",
    "FC Bayern Liveticker": "https://fcbayern.com/de/news/fc-bayern-liveticker-alle-infos-rund-um-unsere-profis"
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache"
}

for name, url in PAGES.items():
    print("\n" + "=" * 45)
    print(name)
    print("=" * 45)

    try:
        response = None

        for attempt in range(1, 3):
            try:
                print(f"Attempt {attempt}/2...")
                response = requests.get(
                    url,
                    headers=HEADERS,
                    timeout=60
                )
                break
            except requests.exceptions.RequestException as error:
                print("Attempt failed:", repr(error))

        if response is None:
            print("Could not retrieve this page after 2 attempts.")
            continue

        print("HTTP status:", response.status_code)
        print("Final URL:", response.url)
        print("Content type:", response.headers.get("Content-Type"))
        print("Cache control:", response.headers.get("Cache-Control"))
        print("ETag:", response.headers.get("ETag"))
        print("Last modified:", response.headers.get("Last-Modified"))

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        title = soup.title.get_text(" ", strip=True) if soup.title else "No page title"
        print("\nPage title:", title)

        print("\nVisible article links:")

        count = 0
        seen = set()

        for link in soup.find_all("a", href=True):
            text = link.get_text(" ", strip=True)
            href = urljoin(url, link["href"])

            if not text or len(text) < 12:
                continue

            if "fcbayern.com" not in href:
                continue

            if "/news/" not in href:
                continue

            if href in seen:
                continue

            seen.add(href)
            count += 1

            print(f"{count}. {text[:180]}")
            print("   " + href)

            if count >= 20:
                break

        print("\nArticle links found:", count)
        print("HTML length:", len(response.text))

    except Exception as error:
        print("ERROR:", repr(error))

print("\nDIRECT PAGE TEST FINISHED")
