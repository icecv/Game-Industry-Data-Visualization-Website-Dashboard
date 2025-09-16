## API Code 
# Game Data

import requests
from datetime import datetime
import time
import json
import pycountry


# get access token from IGDB 
def get_access_token(client_id, client_secret):
    
    auth_url = (
        f"https://id.twitch.tv/oauth2/token"
        f"?client_id={client_id}"
        f"&client_secret={client_secret}"
        f"&grant_type=client_credentials"
    )
    response = requests.post(auth_url)
    if response.status_code == 200:
        data = response.json()
        return data["access_token"]
    else:
        raise Exception("fall, status code:" + str(response.status_code))


# get the data of top20 games everyyear from 2014 to 2024
def get_games_for_year(year, access_token, client_id):
    
    # Setting time range and request headers
    start_ts = int(datetime(year, 1, 1).timestamp())
    end_ts = int(datetime(year+1, 1, 1).timestamp())
    headers = {
        "Client-ID": client_id,
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/json"
    }

    # IGDB URL
    url = "https://api.igdb.com/v4/games"

    # Query statement: Return the game name, release date, rating, company country, etc.
    # Use the rating and number of ratings as filter conditions to select the required data
    query = f"""
    fields name, first_release_date, aggregated_rating, involved_companies.company.name, involved_companies.company.country, cover.url, cover.image_id, genres.name;
    where first_release_date >= {start_ts} & first_release_date < {end_ts} & rating_count > 50;
    sort aggregated_rating desc;
    limit 30;
    """

    #Send request and process the response
    response = requests.post(url, headers=headers, data=query)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Query fall in {year}, status code：{response.status_code}")
        return []
# Some games country is unknown because these games develop by independent developer which is no production company exists
# The following data statistics will exclude these games.

# Define country mapping dictionary
# Due to some issues, IGDB's database outputs wrong Korean names 
# and attributes all Chinese companies to Singapore (because their overseas headquarters are there)
country_mapping = {
    "Korea, Republic of": "Korea",
    "Singapore": "China",
}

# Company to city mapping dictionary
# Because there is no API to integrate game companies and their cities located 
# we manually create a relationship mapping table between cities and companies.
# Convert ISO country code to country
company_mapping = {
    "Naughty Dog": "Santa Monica","Nintendo": "Kyoto","Edmund McMillen": "Santa Cruz","FromSoftware": "Tokyo","Ustwo Games": "London",
    "Yacht Club Games": "Los Angeles","United Front Games": "Vancouver","Electronic Arts": "Redwood City","Ubisoft Montreal": "Montreal",
    "Sony Computer Entertainment": "Tokyo","Devolver Digital": "Austin","Extremely OK Games": "Vancouver","Larian Studios": "Ghent",
    "Microsoft Studios": "Redmond","Activision": "Santa Monica","Bandai Namco Games": "Tokyo","Retro Studios": "Austin","Feral Interactive": "London",
    "Supergiant Games": "San Francisco","Monolith Productions": "Kirkland","Playdigious": "Montpellier","8-4": "Tokyo",
    "Konami": "Tokyo","Iron Galaxy Studios": "Chicago","WB Games": "Burbank","Grezzo": "Tokyo","Nicalis, Inc.": "Santa Ana","2K Sports": "Novato",
    "Nintendo EAD Software Development Group No.4": "Kyoto","Psyonix": "San Diego","Spike Chunsoft": "Tokyo","Image & Form": "Gothenburg","Gearbox Publishing": "Frisco",
    "Square Enix": "Tokyo","Lab42 Games": "Leamington Spa","Klei Entertainment": "Vancouver","Monolith Soft": "Tokyo","Atlus": "Tokyo",
    "Playdead": "Copenhagen","Daniel Mullins Games": "Toronto","The Secret Police": "London","EA Digital Illusions CE": "Stockholm","Turn 10 Studios": "Redmond",
    "Respawn Entertainment": "Los Angeles","Heart Machine": "Los Angeles","SOEDESCO Publishing": "Rotterdam","Thekla, Inc": "San Francisco","QLOC": "Warsaw",
    "Aspyr Media": "Austin","Chucklefish Games": "London","BattleCry Studios": "Austin","Certain Affinity": "Austin","Daedalic Entertainment": "Hamburg",
    "EA Sports": "Vancouver","Bandai Namco Entertainment": "Tokyo","Arkane Studios": "Lyon","Surprise Attack Games": "Melbourne","Team Salvato": "Washington",
    "Freebird Games": "Toronto","Sony Interactive Entertainment": "Tokyo","Team Cherry": "Adelaide","Aksys Games": "Torrance",
    "Guerrilla Games": "Amsterdam","Capcom": "Osaka","22nd Century Toys": "Texas","The Creative Assembly": "Horsham",
    "Virtuos": "Tokyo","Nintendo EPD": "Kyoto","Sandbox Interactive": "Berlin","Annapurna Interactive": "Los Angeles",
    "Studio MDHR": "Oakville","2K Games": "Novato","Ubisoft Kyiv": "Kyiv","Warp Digital Entertainment": "London",
    "Motion Twin": "Bordeaux","Total Mayhem Games": "Rotterdam","Subset Games": "New York","Ubisoft Singapore": "Paris",
    "Resonair": "Tokyo","Sega Europe": "London","Sabotage": "Quebec City","Sega": "Tokyo","Sora": "Tokyo","CD Projekt RED": "Warsaw",
    "11 bit studios": "Warsaw","Endnight Games Ltd": "Vancouver","Versus Evil": "Baltimore","Bifrost Entertainment": "Oslo","Capcom Development Division 1": "Osaka",
    "PlatinumGames": "Osaka","ZA/UM": "Tallinn","The Coalition": "Vancouver","Obsidian Entertainment": "Irvine","Ubisoft Annecy": "Annecy",
    "Hyperbolic Magnetism": "Prague",
    "Magic Digital Studio": "Unknown",# The studio responsible for Magic online game, the specific address has not been announced
    "Vanillaware": "Osaka","Valve": "Bellevue","505 Games": "Milan","Bluepoint Games": "Austin","Nintendo EPD Production Group No. 5": "Kyoto",
    "CyberConnect2": "Fukuoka","Insomniac Games": "Burbank","Monstars": "Tokyo",
    "Thunder Lotus": "Montreal","Tencent Games": "Hangzhou",
    "Crowbar Collective": "Unknown", # An independent game studio with developers around the world
    "inXile Entertainment": "Newport Beach","Wube Software": "Prague","Asobo Studio": "Bordeaux","Hi-Rez Studios": "Alpharetta",
    "Spiderling Games": "London","Something We Made": "Skövde","Witch Beam": "Brisbane","Mobius Digital": "Los Angeles","Skybox Labs": "Burnaby",
    "IO Interactive": "Copenhagen","Deck Nine": "Westminster","DigixArt": "Montpellier","Ember Lab": "Los Angeles","Poncle": "London",
    "24 Bit Games": "Johannesburg","HAL Laboratory": "Tokyo","Level Infinite": "Shenzhen","Drinkbox Studios": "Toronto","Focus Entertainment": "Paris",
    "rose-engine": "Hamburg","DotEmu": "Paris","Second Dinner": "Irvine","BlueTwelve Studio": "Montpellier","Game Freak": "Tokyo",
    "Fellow Traveller": "Melbourne","Nintendo EPD Production Group No. 10": "Kyoto","Wishfully": "Stockholm","MINTROCKET": "Seoul",
    "Remedy Entertainment": "Espoo","Motive Studios": "Montreal","Cognosphere": "Shanghai","Tour De Pizza": "Tampa","Geometric Interactive": "Copenhagen",
    "Team17": "Wakefield","Bethesda Game Studios": "Rockville","Bethesda Softworks": "Rockville","Black Salt Games": "Christchurch",
    "Portkey Games": "Burbank","Neowiz": "Seongnam","Gunfire Games": "Austin","Coffee Stain Studios": "Skövde","LocalThunk": "Toronto",
    "Shared Memory": "Chicago","Square Enix Creative Business Unit I": "Tokyo","Bandai Namco Studios": "Tokyo","Game Science": "Shenzhen",
    "Ubisoft Entertainment": "Paris","Critical Reflex": "Nicosia","Arrowhead Game Studios": "Stockholm","miHoYo": "Shanghai","GSC Game World": "Kyiv",
    "Starry Studio": "Guangzhou","Treyarch": "Santa Monica","The Chinese Room": "Brighton","Garena": "Shenzhen","NetEase Games": "Guangzhou",
    "Streamline Games": "Kuala Lumpur","HoYoverse": "Shanghai","Ninja Theory": "Cambridge","Ubisoft San Francisco": "San Francisco",
    "Nexon Games": "Seongnam","Wooster Games": "New York",
}
def get_country_name(iso_code, year):
    try:
        country = pycountry.countries.get(numeric=str(iso_code).zfill(3))
        country_name = country.name if country else "Unknown"
        
        # Apply country name mapping
        if year >= 2021 and country_name in country_mapping:
            return country_mapping[country_name]
        return country_name
    except:
        return "Unknown"

def get_company_city(company_name):
     return company_mapping.get(company_name, "Unknown")
        
# Building a dataset
def build_dataset_for_years(client_id, client_secret, start_year=2014, end_year=2024):
    access_token = get_access_token(client_id, client_secret)
    dataset = {}
    for year in range(start_year, end_year + 1):
        games = get_games_for_year(year, access_token, client_id)
        year_data = []
        for game in games:
            # Convert Unix timestamp to human-readable date
            ts = game.get("first_release_date")
            release_date = datetime.utcfromtimestamp(ts).strftime("%Y-%m-%d") if ts else "Unknown"
            # Process involved_companies  
            # only take the information of the first company (the production company, not the distribution company)
            companies = game.get("involved_companies", [])
            if companies and isinstance(companies, list):
                first_company = companies[0].get("company", {})
                company_name = first_company.get("name", "Unknown")
                company_country_code = first_company.get("country", "Unknown")
                company_country = get_country_name(company_country_code, year)
                company_city = get_company_city(company_name)
            else:
                company_name = "Unknown"
                company_country = "Unknown"
                company_city = "Unknown"

            # Processing cover image URL
            cover_url = None
            cover_image_id = None
            if "cover" in game and game["cover"]:
                if "url" in game["cover"]:
                    # The relative path returned by IGDB needs to be prefixed
                    cover_url = "https:" + game["cover"]["url"]
                if "image_id" in game["cover"]:
                    cover_image_id = game["cover"]["image_id"]
                    
            # Get game types       
            genres = []
            if "genres" in game and game["genres"]:
                for genre in game["genres"]:
                    if "name" in genre:
                        genres.append(genre["name"])
            
            #Create a data dictionary and store data
            game_entry = {
                "name": game.get("name"),
                "release_date": release_date,
                "aggregated_rating": game.get("aggregated_rating"),
                "company_name": company_name,
                "company_country": company_country,
                "company_city": company_city,
                "cover_url": cover_url,
                "genres": genres
            }
            year_data.append(game_entry)
        dataset[year] = year_data
        
        # Delay 1 second to avoid triggering rate limit
        time.sleep(1)
    return dataset

if __name__ == "__main__":
    CLIENT_ID = "your_igdb_client_id_here"
    CLIENT_SECRET = "your_igdb_client_secret_here"
    
    # Build a dataset of the top 30 best games for each year from 2014 to 2024
    dataset = build_dataset_for_years(CLIENT_ID, CLIENT_SECRET, start_year=2014, end_year=2024)