import requests
import yaml
import csv
import random
import time
from bs4 import BeautifulSoup

CONFIG_FILE = "config.yaml"
OUTPUT_CSV = "inventory_results.csv"

# ---------------------------
# Hard-coded UAPI locations
# ---------------------------
UAPI_LOCATIONS = {
    "North Shreveport": 1,
    "South Shreveport": 2,
    "Bossier City": 4250,
    "Monroe": 4,
    "Alexandria": 3,
    "Texarkana": 5,
}

# ---------------------------
# Scraper: Pipe’s U Pull It
# ---------------------------
def scrape_pipesupullit(make, model, year_min=None, year_max=None):
    url = "https://pipesupullit.net/Home/Inventory"
    payload = {"VehicleMake": make, "VehicleModel": model}
    headers = {"User-Agent": "Mozilla/5.0"}

    r = requests.post(url, data=payload, headers=headers, timeout=15)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    table = soup.find("table")
    if not table:
        return []

    results = []
    for row in table.find_all("tr")[1:]:  # Skip header
        cols = [td.get_text(strip=True) for td in row.find_all("td")]
        if len(cols) < 7:
            continue

        year = None
        try:
            year = int(cols[0])
        except ValueError:
            pass

        if year_min and year and year < year_min:
            continue
        if year_max and year and year > year_max:
            continue

        img_tag = row.find("img")
        photo_url = None
        if img_tag and img_tag.get("src"):
            photo_url = "https://pipesupullit.net/" + img_tag["src"].replace("../", "")

        results.append({
            "site": "Pipe’s U Pull It",
            "year": cols[0],
            "make": cols[1],
            "model": cols[2],
            "color": cols[3],
            "reference": cols[4],
            "row": cols[5],
            "arrival_date": cols[6],
            "location": None,
            "photo_url": photo_url,
            "description": None,
        })

    return results

# ---------------------------
# Scraper: UAPI
# ---------------------------
def scrape_uapi(make, model, year_min=None, year_max=None, location_id=None, location_name=None):
    base_url = "https://www.uapi.biz/inventory"
    params = {
        "option": "com_uapisearch",
        "location": location_id,
        "make": make,
        "model": model.replace(" ", "+"),
        "year": ""
    }

    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        response = requests.get(base_url, params=params, headers=headers, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        results_div = soup.find("div", id="uapi_results")
        if not results_div:
            print(f"  ⚠️ No results at {location_name}")
            return []

        results = []
        vehicle_rows = results_div.find_all("tr", class_="vehicle")
        for vehicle_row in vehicle_rows:
            cols = [td.get_text(strip=True) for td in vehicle_row.find_all("td")]
            if len(cols) < 4:
                continue

            year = cols[0]
            make_text = cols[1]
            model_text = cols[2]
            loc_text = cols[-1]

            # Only include the requested model
            if model.upper() not in model_text.upper():
                continue

            try:
                year_num = int(year)
                if year_min and year_num < year_min:
                    continue
                if year_max and year_num > year_max:
                    continue
            except ValueError:
                pass

            # Get description from the next <tr class="description">
            desc_row = vehicle_row.find_next_sibling("tr", class_="description")
            description = desc_row.get_text(" ", strip=True) if desc_row else None

            results.append({
                "site": "UAPI",
                "year": year,
                "make": make_text,
                "model": model_text,
                "color": None,
                "reference": None,
                "row": None,
                "arrival_date": None,
                "location": location_name,
                "photo_url": None,
                "description": description,
            })

        return results

    except Exception as e:
        print(f"  ⚠️ Failed at {location_name}: {e}")
        return []
# ---------------------------
# Main Runner
# ---------------------------
def main():
    with open(CONFIG_FILE, "r") as f:
        config = yaml.safe_load(f)

    all_results = []

    for site_name, site_config in config["sites"].items():
        delay = site_config.get("delay_seconds", 2)

        if site_name == "pipesupullit":
            for search in site_config["searches"]:
                make = search["make"]
                models = search["model"] if isinstance(search["model"], list) else [search["model"]]
                year_min = search.get("year_min")
                year_max = search.get("year_max")

                for model in models:
                    print(f"🔍 Searching {site_name}: {make} {model} ({year_min or 'any'}–{year_max or 'any'})")
                    results = scrape_pipesupullit(make, model, year_min, year_max)
                    all_results.extend(results)
                    time.sleep(random.uniform(delay, delay + 2))

        elif site_name == "uapi":
            selected_locations = site_config.get("locations", [])
            for location_name in selected_locations:
                location_id = UAPI_LOCATIONS.get(location_name)
                if not location_id:
                    print(f"  ⚠️ Unknown location '{location_name}' — skipping.")
                    continue

                for search in site_config["searches"]:
                    make = search["make"]
                    models = search["model"] if isinstance(search["model"], list) else [search["model"]]
                    year_min = search.get("year_min")
                    year_max = search.get("year_max")

                    for model in models:
                        print(f"🔍 Searching {site_name.upper()} ({location_name}): {make} {model} ({year_min or 'any'}–{year_max or 'any'})")
                        results = scrape_uapi(make, model, year_min, year_max, location_id, location_name)
                        all_results.extend(results)
                        time.sleep(random.uniform(delay, delay + 2))

        else:
            print(f"⚠️ Unknown site: {site_name}")

    # ---------------------------
    # Save to CSV
    # ---------------------------
    if all_results:
        fieldnames = [
            "site", "year", "make", "model", "color",
            "reference", "row", "arrival_date", "location",
            "photo_url", "description"
        ]

        # Fill missing keys
        for r in all_results:
            for key in fieldnames:
                if key not in r:
                    r[key] = None

        with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(all_results)

        print(f"\n✅ Saved {len(all_results)} records to {OUTPUT_CSV}")
    else:
        print("⚠️ No matching vehicles found.")

if __name__ == "__main__":
    main()
