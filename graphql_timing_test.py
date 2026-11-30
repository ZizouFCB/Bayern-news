
import time
import requests
from datetime import datetime, timezone

URL = "https://fcbayern.com/graphql"

HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "ArenaAppAndroid",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache"
}

NEWS_QUERY = """
query {
  articles(
    channelId: "fcbayern.com-de-de"
    count: 20
    offset: 0
  ) {
    results {
      id
      path
      pageTitle
      publicationDate
      lastModificationDate
    }
  }
}
"""

TICKER_QUERY = """
query {
  article(
    channelId: "fcbayern.com-de-de"
    id: "d2d3bd0a-129a-40b5-adf6-32ce0ec1d0b8"
  ) {
    pageTitle
    lastModificationDate
    contentBlocks {
      __typename
      ... on History {
        entries {
          header
          title
          content {
            __typename
            ... on MarkdownText {
              contentHtml {
                html
              }
            }
          }
        }
      }
    }
  }
}
"""


def now():
    return datetime.now(timezone.utc).isoformat()


def test_graphql(name, query):
    print("\n" + "=" * 45)
    print(name)
    print("=" * 45)

    print("Request started:", now())

    start = time.perf_counter()

    try:
        response = requests.post(
            URL,
            json={"query": query},
            headers=HEADERS,
            timeout=60
        )

        elapsed = time.perf_counter() - start

        print("Request finished:", now())
        print("Response time:", round(elapsed, 3), "seconds")
        print("HTTP status:", response.status_code)

        for header in [
            "Date",
            "Age",
            "Cache-Control",
            "ETag",
            "Last-Modified",
            "X-Cache",
            "CF-Cache-Status",
            "Via"
        ]:
            print(
                header + ":",
                response.headers.get(header, "Not provided")
            )

        response.raise_for_status()

        data = response.json()

        if "errors" in data:
            print("GraphQL errors:", data["errors"])
            return

        if name == "GERMAN NEWS":
            results = data["data"]["articles"]["results"]

            print("\nArticles returned:", len(results))

            for article in results[:10]:
                print("\nTitle:", article.get("pageTitle"))
                print("Published:", article.get("publicationDate"))
                print("Modified:", article.get("lastModificationDate"))
                print("Path:", article.get("path"))

        else:
            article = data["data"]["article"]

            if not article:
                print("No ticker article returned.")
                return

            print("\nTicker page:", article.get("pageTitle"))
            print("Page modified:", article.get("lastModificationDate"))

            for block in article.get("contentBlocks", []):
                if block.get("__typename") != "History":
                    continue

                entries = block.get("entries", [])

                print("Ticker entries returned:", len(entries))

                for entry in entries[:5]:
                    print("\nHeader:", entry.get("header"))
                    print("Title:", entry.get("title"))

        print("\nTest completed:", now())

    except Exception as error:
        elapsed = time.perf_counter() - start
        print("Request failed:", repr(error))
        print("Elapsed:", round(elapsed, 3), "seconds")
        print("Failure time:", now())


print("FC BAYERN GRAPHQL TIMING DIAGNOSTIC")
print("Diagnostic started:", now())

test_graphql("GERMAN NEWS", NEWS_QUERY)
test_graphql("LIVETICKER", TICKER_QUERY)

print("\nDIAGNOSTIC FINISHED:", now())
