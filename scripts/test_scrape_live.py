"""Quick live scrape test against Tippecanoe County portal."""

from etl.scrape import TippecanoeScraper

scraper = TippecanoeScraper()
restaurants = scraper.scrape_restaurants(max_pages=2)
print(f"Restaurants scraped: {len(restaurants)}")
if restaurants:
    print("First:", restaurants[0]["name"])
    print("Last:", restaurants[-1]["name"])
    est_id = restaurants[0]["establishment_id"]
    inspections = scraper.scrape_inspections(est_id)
    print(f"Inspections for {est_id}: {len(inspections)}")
    if inspections:
        print("Sample inspection:", inspections[0])
