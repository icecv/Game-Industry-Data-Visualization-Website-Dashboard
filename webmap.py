# Final Dashboard (one) code (replace with code and comments)

import folium
import pandas as pd
import geopandas as gpd
import requests
from folium.features import GeoJsonTooltip, GeoJsonPopup
import panel as pn
from folium.plugins import FloatImage

# Initialize Panel extension
pn.extension() # do not remove

# Mapbox access token
mapbox_access_token = 'your_mapbox_token_here'

# Mapbox tile URL
tile_url = f'https://api.mapbox.com/styles/v1/mapbox/light-v9/tiles/{{z}}/{{x}}/{{y}}?access_token={mapbox_access_token}'

# Read global country border data
geojson_url = "https://raw.githubusercontent.com/datasets/geo-boundaries-world-110m/master/countries.geojson"
world = gpd.read_file(geojson_url)

# Create a year selector from 2014 to 2024
year_selector = pn.widgets.Select(
    name='Year',
    options=list(range(2014, 2025)),
    value=2024
)

# Create a metric selector for dashboard
metric_selector = pn.widgets.Select(
    name='Data to Display',
    options=['Game Count', 'GDP', 'Internet Usage'],
    value='Game Count'
)

# Create a checkbox to toggle game markers
show_game_markers_checkbox = pn.widgets.Checkbox(
    name='Show Game Markers', 
    value=True
)

# Correction of name
country_name_mapping = {
    "Korea, Rep.": "Korea",
}

# Get city coordinates from OpenStreetMap's Nominatim API
def get_city_coordinates(city):
        
    try:
        # Query city coordinates using OpenStreetMap's Nominatim API
        params = {
            "q": city,          
            "format": "json",  
            "limit": 1         
        }
        response = requests.get(
            "https://nominatim.openstreetmap.org/search", 
            params=params,
            headers={'User-Agent': 'GameMapApplication/1.0'}  
        )
        
        # Get and check the results
        if response.status_code == 200 and response.json():
            location = response.json()[0]
            return (float(location['lat']), float(location['lon']))
            
        print(f"Could not find coordinates for {city}")
        return None
    
    except Exception as e:
        print(f"Error fetching coordinates for {city}: {e}")
        return None

# City coordinates cache
city_coords_cache = {}

# Adding Game Markers
def add_game_markers(map, year, df):
    city_games = {}
    games = dataset.get(year, [])

    # Get company data
    for game in games:
        country = game.get("company_country")
        if country == "Unknown" or country is None:
            continue
            
        company_name = game.get("company_name", "Unknown")
        # Get the city of the game development company
        city_name = game.get("company_city")
 
        # Skip gamecompany without city information
        if city_name == "Unknown" or city_name is None:
            continue

        # Map the city corresponding to the company
        if city_name not in city_games:
            city_games[city_name] = {"games": [], "country": country}
            
        city_games[city_name]["games"].append(game)
            
    for city_name, city_data in city_games.items():
        
        games_in_city = city_data["games"]
        country = city_data["country"]
        
        # Check city coordinates
        cache_key = city_name
        if cache_key not in city_coords_cache:
            coords = get_city_coordinates(city_name)
            
            if coords:
                city_coords_cache[cache_key] = coords
            else:
                print(f"Could not find coordinates for {city_name}, {country}")
                continue
        
        # Get coordinates from cache
        coords = city_coords_cache.get(cache_key)
        
        if coords:
            
            # Create HTML content containing all games
            html = f"""
            <div style="width:250px; max-height:400px; overflow-y:auto; font-family:Arial;">
                <h3 style="margin-bottom:5px;">{city_name}, {country}</h3>
            """
            
            # Add information about each game
            for game in games_in_city:
                game_name = game.get("name", "Unknown")
                company_name = game.get("company_name", "Unknown")
                genres = game.get("genres", [])
                genres_str = ", ".join(genres) if genres else "Unknown"
                cover_url = game.get('cover_url')
                
                html += f"""
                <div style="margin-top:10px; padding-top:10px; border-top:1px solid #eee;">
                    <h4 style="margin-bottom:5px;">{game_name}</h4>
                    <div style="display:flex; align-items:center;">
                        <img src="{cover_url}" style="width:80px; height:auto; margin-right:10px; border-radius:5px;">
                        <div>
                            <p><b>Release Date:</b> {game.get('release_date', 'Unknown')}</p>
                            <p><b>Type:</b> {genres_str}</p>
                            <p><b>Major Release Companies:</b> {company_name}</p>
                        </div>
                    </div>
                </div>
                """
            
            html += "</div>"
            
            iframe = folium.IFrame(html=html, width=270, height=200)
            popup = folium.Popup(iframe)
            
            # Create a game marker
            folium.Marker(
                location=coords,
                popup=popup,
                tooltip=city_name,
                icon=folium.Icon(color='blue', icon='gamepad', prefix='fa')
            ).add_to(map)

# Update the map display under different conditions
def update_map(year, metric, show_game_markers):
    # Initialize the map
    map = folium.Map(location=[20, 0], zoom_start=2, tiles=tile_url, attr='Mapbox')
    
    # Choose a color scheme and process the data based on different filter criteria
    
    # When the map displays game data
    if metric == 'Game Count' :
        color_scheme = 'YlOrRd'
        
        # Get game data
        country_game_data = {}
        games = dataset.get(year, [])
        
        # Traverse the game data and count the number
        for game in games:
            country = game["company_country"]
            game_name = game["name"]
            
            if country != "Unknown":
                if country not in country_game_data:
                    country_game_data[country] = {"count": 0, "games": []}
                
                country_game_data[country]["count"] += 1  
                country_game_data[country]["games"].append(game_name)
        
        # Organize data and store it in Data Frame
        data_list = []
        for country, details in country_game_data.items():
            data_list.append({
                "country": country, 
                "game_count": details["count"], 
                "game_list": "; ".join(details["games"])
            })
        df = pd.DataFrame(data_list)
        
        # Generate Choropleth Colormap Settings
        columns = ["country", "game_count"]
        legend_name = f"Number of Popular Games ({year})"
        tooltip_fields = ["name", "game_count"]
        tooltip_aliases = ["Country:", f"Popular Games ({year}):"]
        
        # Pop up game list when mouse click
        popup = GeoJsonPopup(
            fields=["name", "game_list"], 
            aliases=["Country:", f"Top Games in {year}:"],
            localize=True,
            sticky=True,
            labels=True,
        )

    # When the map displays GDP data
    elif metric == 'GDP':
        color_scheme = 'Blues'
        
        # Get GDP data
        country_gdp_data = {}
        
        if year in world_bank_dataset:
            year_data = world_bank_dataset[year]
            
            # Traverse the GDP data
            for country, country_data in year_data.items():
                gdp_value = country_data.get('gdp')
                
                if gdp_value is not None:
                    
                    gdp_billion = gdp_value / 1_000_000_000
                    mapped_country = country_name_mapping.get(country, country)
                    country_gdp_data[mapped_country] = {"value": gdp_billion}
        
        # Organize data and store it in Data Frame
        data_list = []
        for country, details in country_gdp_data.items():
            data_list.append({
                "country": country,
                "gdp": details["value"]
            })
        df = pd.DataFrame(data_list)
        
        # Generate Choropleth Colormap Settings
        columns = ["country", "gdp"]
        legend_name = f"GDP in billions USD ({year})"
        tooltip_fields = ["name", "gdp"]
        tooltip_aliases = ["Country:", f"GDP (billions USD, {year}):"]
        scale_type = 'log'
        popup = None

    # When the map display Internet Usage data
    else: 
        color_scheme = 'Greens'
        
        # Get Internet usage data
        country_internet_data = {}
        
        if year in world_bank_dataset:
            year_data = world_bank_dataset[year]
            
            # Traverse the internet usage data
            for country, country_data in year_data.items():
                internet_value = country_data.get('internet_usage')
                
                if internet_value is not None:

                    mapped_country = country_name_mapping.get(country, country)
                    country_internet_data[mapped_country] = {
                        "value": internet_value
                    }
        
        # Organize data and store it in Data Frame
        data_list = []
        for country, details in country_internet_data.items():
            data_list.append({
                "country": country,
                "internet_usage": details["value"]
            })
        df = pd.DataFrame(data_list)
        
        # Generate Choropleth Colormap Settings
        columns = ["country", "internet_usage"]
        legend_name = f"Internet Usage % ({year})"
        tooltip_fields = ["name", "internet_usage"]
        tooltip_aliases = ["Country:", f"Internet Usage % ({year}):"]
        scale_type = 'linear' 
        popup = None
        
    # If there is no data, create an empty DataFrame
    if not data_list:
        print(f"No data available for {metric} in {year}")
        df = pd.DataFrame(columns=["country"])
    
    # Merge data
    merged_world = world.merge(df, left_on="name", right_on="country", how="left")
    
    
    # Generate Choropleth Colormap
    choropleth = folium.Choropleth(
        geo_data=geojson_url,
        name=legend_name,
        data=df,
        columns=columns,
        key_on="feature.properties.name",
        fill_color=color_scheme,
        fill_opacity=0.7,
        line_weight=0.1,
        line_color='black',
        legend_name=legend_name,
        highlight=True,
        nan_fill_color="white",
        nan_fill_opacity=0.5,
        bins=8,
        smooth_factor=0,
        scale_type=scale_type if metric != 'Game Count' else None
    ).add_to(map)
    
    
    # Display country information when mouse hover
    tooltip = GeoJsonTooltip(
        fields=tooltip_fields,
        aliases=tooltip_aliases,
        localize=True,
        sticky=False,
        labels=True
    )
    
    # Default country border style
    def style_function(feature):
        return {
            "color": "black",
            "weight": 0.5
        }
    
    # Define mouse hover highlight style
    def highlight_function(feature):
        return {
            "fillColor": "#FF6347",
            "color": "black",
            "weight": 2.5,
            "fillOpacity": 0.7
        }
    
    # Create GeoJson transparent layer, support mouse interaction + highlight
    geojson_layer = folium.GeoJson(
        merged_world,
        style_function=style_function,
        highlight_function=highlight_function,
        tooltip=tooltip
    )
    
    # If there is a popup, add it to the GeoJson layer
    if popup:
        geojson_layer.add_child(popup)
    
    geojson_layer.add_to(map)
    
    # Adding a layer controller
    folium.LayerControl().add_to(map)

    # Choose whether to display the game marker
    if show_game_markers:
        add_game_markers(map, year, df)
    
    # Convert a Folium map to a Panel object
    folium_pane = pn.pane.plot.Folium(map, height=600, width=900)
    return folium_pane

# Bind the update map function to the year selector, the metric selector and the marker checkbox
interactive_map = pn.bind(update_map, year_selector, metric_selector, show_game_markers_checkbox) 

# Create dashboard
dashboard = pn.Column(
    pn.Row(
        pn.Column(year_selector, metric_selector, show_game_markers_checkbox, width=200),
        sizing_mode='stretch_width'
    ),
    pn.Row(interactive_map, sizing_mode='stretch_width'),
    sizing_mode='stretch_width'
)

dataset = {}  # Will be set by main.py
world_bank_dataset = {}  # Will be set by main.py