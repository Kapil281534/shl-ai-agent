import json
import requests
from bs4 import BeautifulSoup


BASE_URL = "https://www.shl.com"


def scrape_shl_catalog():

    url = "https://www.shl.com/solutions/products/product-catalog/"

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(url, headers=headers)

    soup = BeautifulSoup(response.text, "html.parser")

    assessments = []

    links = soup.find_all("a")

    visited = set()

    for link in links:

        href = link.get("href")

        text = link.get_text(strip=True)

        if not href:
            continue

        if "/products/product-catalog/view/" not in href:
            continue

        full_url = BASE_URL + href

        if full_url in visited:
            continue

        visited.add(full_url)

        print("Scraping:", text)

        assessment_data = scrape_assessment_details(
            full_url,
            text
        )

        assessments.append(assessment_data)

    # save json
    with open(
        "app/data/shl_catalog.json",
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            assessments,
            f,
            indent=4,
            ensure_ascii=False
        )

    print(f"\nSaved {len(assessments)} assessments.")


def scrape_assessment_details(url, name):

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    description = ""
    test_type = "Assessment"
    duration = ""
    remote_testing = ""
    adaptive_support = ""

    try:

        response = requests.get(
            url,
            headers=headers,
            timeout=10
        )

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        # description
        paragraphs = soup.find_all("p")

        if paragraphs:
            description = " ".join(
                p.get_text(strip=True)
                for p in paragraphs[:5]
            )

        # whole page text
        page_text = soup.get_text(
            " ",
            strip=True
        ).lower()

        # duration
        if "minutes" in page_text:
            duration = "Available"

        # remote testing
        if "remote" in page_text:
            remote_testing = "Yes"

        # adaptive testing
        if "adaptive" in page_text:
            adaptive_support = "Yes"

    except Exception as e:

        print("Error scraping:", url)
        print(e)

    return {
        "name": name,
        "url": url,
        "description": description,
        "test_type": test_type,
        "duration": duration,
        "remote_testing": remote_testing,
        "adaptive_support": adaptive_support
    }


if __name__ == "__main__":

    scrape_shl_catalog()