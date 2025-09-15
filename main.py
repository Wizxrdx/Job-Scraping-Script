import json
import requests
import pandas as pd
import urllib.parse

def create_search_state(url):
    parsed = urllib.parse.urlparse(url)
    qs = urllib.parse.parse_qs(parsed.query)
    search_state_str = qs.get("searchState", [None])[0]

    search_state = json.loads(urllib.parse.unquote(search_state_str))
    return search_state

def get_total_count(url):
    endpoint = "https://hiring.cafe/api/search-jobs/get-total-count"
    search_state = create_search_state(url)

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Content-Type": "application/json"
    }

    payload = {
        "searchState": search_state
    }

    resp = requests.post(endpoint, json=payload, headers=headers)
    resp.raise_for_status()
    data = resp.json()
    return data["collapsedTotal"] + 1

def scrape_hiring_cafe(url, page, size):
    endpoint = "https://hiring.cafe/api/search-jobs"

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Content-Type": "application/json"
    }

    payload = {
        "page": page,
        "searchState": create_search_state(url),
        "size": size,
    }

    # Call API with the searchState payload
    resp = requests.post(endpoint, json=payload, headers=headers)
    resp.raise_for_status()
    data = resp.json()

    return data["results"]


if __name__ == "__main__":
    columns = {
        "v5_processed_job_data.core_job_title": "Job Title",
        "v5_processed_company_data.name": "Company",
        "v5_processed_job_data.formatted_workplace_location": "Location",
        "v5_processed_company_data.industries": "Industries",
        "v5_processed_job_data.workplace_type": "Workplace Type",
        "v5_processed_job_data.bachelors_degree_requirement": "Degree Required",
        "v5_processed_job_data.technical_tools": "Technical Tools",
        "v5_processed_job_data.monthly_min_compensation": "Min Salary",
        "v5_processed_job_data.monthly_max_compensation": "Max Salary",
        "apply_url": "Job Link",
    }

    url = "https://hiring.cafe/?searchState=%7B%22searchQuery%22%3A%22marketing+director%22%2C%22dateFetchedPastNDays%22%3A14%2C%22locations%22%3A%5B%7B%22id%22%3A%22ZhY1yZQBoEtHp_8UErzY%22%2C%22types%22%3A%5B%22administrative_area_level_1%22%5D%2C%22address_components%22%3A%5B%7B%22long_name%22%3A%22New+York%22%2C%22short_name%22%3A%22NY%22%2C%22types%22%3A%5B%22administrative_area_level_1%22%5D%7D%2C%7B%22long_name%22%3A%22United+States%22%2C%22short_name%22%3A%22US%22%2C%22types%22%3A%5B%22country%22%5D%7D%5D%2C%22formatted_address%22%3A%22New+York%2C+United+States%22%2C%22population%22%3A19274244%2C%22workplace_types%22%3A%5B%5D%2C%22options%22%3A%7B%22flexible_regions%22%3A%5B%22anywhere_in_country%22%2C%22anywhere_in_continent%22%2C%22anywhere_in_world%22%5D%7D%7D%5D%7D"
    data = scrape_hiring_cafe(url, 0, get_total_count(url))
    full_data_df = pd.json_normalize(data)
    jobs_df = full_data_df[columns.keys()].rename(columns=columns)
    jobs_df.to_csv("hiring_cafe_jobs.csv", index=False)
    print(f"{len(jobs_df)} jobs saved to hiring_cafe_jobs.csv.")