# Game Industry Data Visualization Dashboard
import panel as pn

# Import existing modules (keep original file names)
from api_game_data import build_dataset_for_years, CLIENT_ID, CLIENT_SECRET
from api_world_data import build_dataset as build_world_dataset

def main():
    print("Fetching data...")
    
    # Get data using existing code
    dataset = build_dataset_for_years(CLIENT_ID, CLIENT_SECRET)
    world_bank_dataset = build_world_dataset()
    
    # Import and run dashboard (need to add these two lines in webmap.py)
    import webmap
    webmap.dataset = dataset
    webmap.world_bank_dataset = world_bank_dataset
    
    print("Starting dashboard...")
    webmap.dashboard.show(port=5007)
    
    # Export HTML
    from bokeh.resources import INLINE
    webmap.dashboard.save('dashboard.html', embed=True, resources=INLINE)
    print("Exported dashboard.html")

if __name__ == "__main__":
    main()