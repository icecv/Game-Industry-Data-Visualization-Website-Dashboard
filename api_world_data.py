## API Code 
# GDP and net usage Data

import pandas as pd
import requests
import time

# Establish a collection of countries that need to record development data
game_countries = {
    "United States", "Japan", "Finland", "United Kingdom", "Canada", 
    "Belgium", "Poland", "Denmark", "Sweden", "Mexico", "Netherlands", 
    "Germany", "Australia", "France", "China", "Ukraine", "Estonia", 
    "Italy", "Austria", "Czechia", "Norway", "Korea, Rep.", "New Zealand", 
    "Cyprus", "Malaysia", "South Africa"
}
# Because the World Bank data is only recorded until 2023, the data for 2024 is manually added.
gdp_2024_data = {
    "United States": 29149000000000,"China": 18353000000000,"Japan": 4110000000000,"Germany": 4590000000000,"United Kingdom": 3490000000000,
    "France": 3130000000000,"India": 3930000000000,"Italy": 2330000000000,"Canada": 2240000000000,"Russia": 2410000000000,
    "Brazil": 2330000000000,"Korea, Rep.": 1800000000000,"Australia": 1700000000000,"Mexico": 1400000000000,"Spain": 1500000000000,
    "Indonesia": 1300000000000,"Netherlands": 1100000000000,"Saudi Arabia": 1100000000000,"Turkey": 1000000000000,"Switzerland": 900000000000,
    "Poland": 800000000000,"Sweden": 700000000000,"Belgium": 600000000000,"Austria": 500000000000,"Norway": 550000000000,
    "Denmark": 420000000000,"Finland": 310000000000,"Czech Republic": 300000000000,"Malaysia": 420000000000,"Ukraine": 180000000000,
    "New Zealand": 260000000000,"Estonia": 40000000000,"Cyprus": 28000000000
}
internet_2024_data = {
    "United States": 95.0,"China": 78.0,"Japan": 96.0,"Germany": 94.0,"United Kingdom": 98.0,"France": 93.0,"India": 60.0,
    "Italy": 83.0,"Canada": 97.5,"Russia": 85.0,"Brazil": 81.0,"Korea, Rep.": 98.0,"Australia": 95.0,"Mexico": 78.0,
    "Spain": 93.0,"Indonesia": 77.0,"Netherlands": 97.0,"Saudi Arabia": 95.0,"Turkey": 82.0,"Switzerland": 96.0,
    "Poland": 85.0,"Sweden": 99.0,"Belgium": 94.0,"Austria": 92.0,"Norway": 99.5,"Denmark": 99.0,"Finland": 98.0,
    "Czech Republic": 88.0,"Malaysia": 83.0,"Ukraine": 82.0,"New Zealand": 94.0,"Estonia": 90.0,"Cyprus": 87.0
}
# Establish country code mapping to facilitate API calls
country_name_to_code = {
    "United States": "US","Japan": "JP","Finland": "FI","United Kingdom": "GB","Canada": "CA","Belgium": "BE",
    "Poland": "PL","Denmark": "DK","Sweden": "SE","Mexico": "MX","Netherlands": "NL","Germany": "DE",
    "Australia": "AU","France": "FR","China": "CN","Ukraine": "UA","Estonia": "EE","Italy": "IT",
    "Austria": "AT","Czechia": "CZ","Norway": "NO","Korea, Rep.": "KR","New Zealand": "NZ","Cyprus": "CY",
    "Malaysia": "MY","South Africa": "ZA"
}


# Get data for the countries from 2014 to 2023
# By calling the World Bank's API
def get_world_bank_data_for_countries(indicator, countries, start_year=2014, end_year=2023):
    
    # Initialize list
    all_records = []
    
    # Because the World Bank API uses the RESTful API model 
    # data is obtained through HTTP GET requests, and URL are used to specify query conditions
    # Build the API URL, get data for all countries and filter it
    for country in countries:
        code = country_name_to_code[country]
        base_url = f"http://api.worldbank.org/v2/country/{code}/indicator/"
        format_url = f"{indicator}?date={start_year}:{end_year}&format=json&per_page=300"
        url = base_url + format_url
        page = 1

        # Create a list to store the processed data of the countries 
        country_data = []

        # Handling API paging requests
        while True:
            page_url = url + "&page=" + str(page)
            response = requests.get(page_url)
            
            if response.status_code != 200:
                print(f"Request failed: {response.status_code}")
                print(f"Related content: {response.text}")
                break
                
            data = response.json()
            
            # If there are no more pages
            if len(data) < 2 or len(data[1]) == 0:
                break
                
            # Filter data for the current country
            for entry in data[1]:
                if entry['country']['value'] == country and entry['value'] is not None:
                    country_data.append({
                        'country': entry['country']['value'],
                        'country_code': entry['country']['id'],
                        'year': int(entry['date']),
                        'value': entry['value']
                    })
            
            page += 1
            
            # Delay 1 second to avoid triggering rate limit
            time.sleep(1)
        
        all_records.extend(country_data)
    
    return all_records

def build_dataset():
    
    # Get GDP data
    gdp_records = get_world_bank_data_for_countries("NY.GDP.MKTP.CD", game_countries)
    
    # Get Internet usage data
    internet_records = get_world_bank_data_for_countries("IT.NET.USER.ZS", game_countries)
    
    # Create a dataset
    dataset = {}
    
    # Process data from 2014 to 2023
    for year in range(2014, 2024):
        year_data = {}
        
        for country in game_countries:
            country_data = {
                'country': country,
                'gdp': None,
                'internet_usage': None
            }
            
            # Fill in GDP data
            for record in gdp_records:
                if record['country'] == country and record['year'] == year:
                    country_data['gdp'] = record['value']
                    country_data['gdp_millions'] = record['value'] / 1000000
                    break
            
            # Populate internet usage data
            for record in internet_records:
                if record['country'] == country and record['year'] == year:
                    country_data['internet_usage'] = record['value']
                    break
            
            
            year_data[country] = country_data
        
        dataset[year] = year_data
    
    # Added manual data for 2024
    dataset[2024] = {}
    for country in game_countries:
        gdp = gdp_2024_data.get(country)
        internet = internet_2024_data.get(country)     
        dataset[2024][country] = {
            'country': country,
            'gdp': gdp,
            'gdp_millions': gdp / 1000000 if gdp is not None else None,
            'internet_usage': internet
        }
    
    return dataset

if __name__ == "__main__":
    
    # Build a dataset for each country from 2014 to 2024
    world_bank_dataset = build_dataset()