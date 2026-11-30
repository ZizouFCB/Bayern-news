
import requests
import time
import hashlib
from datetime import datetime, timezone

URL = "https://fcbayern.com/graphql"

HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "ArenaAppAndroid"
}

QUERIES = {
    "GERMAN NEWS": """
    query {
      articles(channelId: "fcbayern.com-de-de", count: 20, offset: 0) {
        results {
          id
          pageTitle
          publicationDate
          lastModificationDate
        }
      }
    }
    """,
    "LIVETICKER": """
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
                  contentHtml { html }
                }
              }
            }
          }
        }
      }
    }
    """
}


def test(name, query, bypass, round_number):
    headers = dict(HEADERS)
    url = URL

    if bypass:
        headers["Cache-Control"] = "no-cache, no-store, max-age=0"
        headers["Pragma"] = "no-cache"
        url += f"?cachecheck={time.time_ns()}"

    print("\n", name, "| Round", round_number)
    print("Mode:", "CACHE BYPASS ATTEMPT" if bypass else "NORMAL")
    print("Started:", datetime.now(timezone.utc).isoformat())

    start = time.perf_counter()

    try:
        response = requests.post(
            url,
            json={"query": query},
            headers=headers,
            timeout=30
        )

        elapsed = time.perf_counter() - start

        print("HTTP:", response.status_code)
        print("Seconds:", round(elapsed, 3))

        for h in ["Date", "Age", "Cache-Control", "ETag",
                  "Last-Modified", "X-Cache", "CF-Cache-Status"]:
            print(h + ":", response.headers.get(h, "Not provided"))

        response.raise_for_status()
        data = response.json()

        if "errors" in data:
            print("GraphQL errors:", data["errors"])
            return

        signature = hashlib.sha256(
            response.content
        ).hexdigest()[:16]

        print("Response signature:", signature)

        if name == "GERMAN NEWS":
            results = data["data"]["articles"]["results"]
            for article in results[:3]:
                print(
                    article.get("pageTitle"),
                    "| Published:", article.get("publicationDate"),
                    "| Modified:", article.get("lastModificationDate")
                )
        else:
            article = data["data"]["article"]
            print("Page modified:", article.get("lastModificationDate"))

            for block in article.get("contentBlocks", []):
                if block.get("__typename") == "History":
                    for entry in block.get("entries", [])[:3]:
                        print(
                            "Ticker:", entry.get("header"),
                            "|", entry.get("title")
                        )

    except Exception as error:
        print("ERROR:", repr(error))


print("FC BAYERN CACHE COMPARISON")
print("Started:", datetime.now(timezone.utc).isoformat())

for round_number in range(1, 4):
    for name, query in QUERIES.items():
        test(name, query, False, round_number)
        test(name, query, True, round_number)

    if round_number < 3:
        time.sleep(10)

print("\nCACHE COMPARISON FINISHED")
