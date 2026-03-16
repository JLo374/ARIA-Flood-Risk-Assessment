import os
import numpy as np
import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
from urllib.parse import quote
import osmnx as ox

def main():
    # ==========================================
    # Phase 1: Environment & Setup (Cell 1-4)
    # ==========================================
    print(f'geopandas {gpd.__version__} ✓')
    print('All imports OK — Glass Box is ready!\n')

    # Read directly from TGOS
    TGOS_BASE = 'https://www.tgos.tw/tgos/VirtualDir/Product/3fe61d4a-ca23-4f45-8aca-4a536f40f290/'
    FILENAME  = '鄉(鎮、市、區)界線1140318.zip'
    url = TGOS_BASE + quote(FILENAME)

    print('Reading township boundaries from TGOS ...')
    townships = gpd.read_file(url, layer='TOWN_MOI_1140318')
    print('Done!')

    print('Shape:', townships.shape)      
    print('CRS  :', townships.crs)      
    print('Geometry types:\n', townships.geometry.geom_type.head(), '\n')

    # Reprojection
    ntu_point = gpd.GeoDataFrame(
        {'name': ['NTU Civil Eng.']},
        geometry=gpd.points_from_xy([121.5413], [25.0174]),
        crs='EPSG:4326'                    
    )
    print('Before reprojection (WGS84, degrees):', ntu_point.geometry.values[0])

    ntu_twd97 = ntu_point.to_crs(epsg=3826)  
    print('After reprojection (TWD97, meters):', ntu_twd97.geometry.values[0], '\n')

    townships_3826 = townships.to_crs(epsg=3826)

    # Geometric Properties
    townships['area_4326'] = townships.area  
    townships_3826['area_m2'] = townships_3826.area
    townships_3826['area_km2'] = townships_3826['area_m2'] / 1000000  

    print('Top 10 largest townships by area (km²):')
    print(townships_3826.nlargest(10, 'area_km2')[['COUNTYNAME', 'TOWNNAME', 'area_km2']].to_string(index=False), '\n')

    # ==========================================
    # Phase 2: AI-Collaborative (Cell 5-8)
    # ==========================================
    
    # Cell [5] — The Buffer Zone
    buffer_wrong = ntu_point.buffer(500)
    buffer_correct = ntu_twd97.buffer(500)

    print("Bounds of EPSG:4326 buffer (Wrong):", buffer_wrong.total_bounds)
    print("Bounds of EPSG:3826 buffer (Correct):", buffer_correct.total_bounds)
    print(f"Area of correct buffer: {buffer_correct.area.values[0]:,.2f} m²\n")

    # Cell [6] — Spatial Join (sjoin)
    center_x = ntu_twd97.geometry.x[0]
    center_y = ntu_twd97.geometry.y[0]

    np.random.seed(42)
    random_x = center_x + np.random.uniform(-400, 400, 10)
    random_y = center_y + np.random.uniform(-400, 400, 10)

    shelters_fake = gpd.GeoDataFrame(
        {'id': range(10)},
        geometry=gpd.points_from_xy(random_x, random_y),
        crs='EPSG:3826'
    )
    buf_correct_gdf = gpd.GeoDataFrame(geometry=buffer_correct, crs='EPSG:3826')
    shelters_inside = gpd.sjoin(shelters_fake, buf_correct_gdf, predicate='within')
    print(f"Random shelters INSIDE the buffer: {len(shelters_inside)} out of {len(shelters_fake)}\n")

    # Cell [7] — Interactive Map with .explore()
    os.makedirs("outputs", exist_ok=True)
    buf_4326 = buf_correct_gdf.to_crs(epsg=4326)
    shelters_4326 = shelters_fake.to_crs(epsg=4326)
    taipei_townships = townships[townships['COUNTYNAME'] == '臺北市']

    m = taipei_townships.explore(color="lightgray", style_kwds={"fillOpacity": 0.2})
    m = buf_4326.explore(m=m, color="blue", style_kwds={"fillOpacity": 0.3})
    m = shelters_4326.explore(m=m, color="red", marker_kwds={"radius": 5})
    m.save("outputs/cell7_map.html")
    print("Saved Cell 7 map to outputs/cell7_map.html\n")

    # Cell [8] — Data Ingestion from OpenStreetMap
    try:
        bridges = ox.features_from_place("Da'an District, Taipei, Taiwan", tags={'bridge': True})
        print(f"Downloaded {len(bridges)} bridge features in Da'an.")
        print("Geometry type distribution:\n", bridges.geom_type.value_counts())
        
        if not bridges.is_valid.all():
            bridges.geometry = bridges.geometry.make_valid()
            print("Fixed invalid geometries.")
        print("All bridge geometries valid:", bridges.is_valid.all(), "\n")
    except Exception as e:
        print(f"OSMnx failed to download bridges: {e}\n")

    # ==========================================
    # Lab 1 — The Buffer Unit Trap
    # ==========================================
    print("Running Lab 1: River Polygon Buffer...")
    rivers = gpd.read_file('https://gic.wra.gov.tw/Gis/gic/API/Google/DownLoad.aspx?fname=RIVERPOLY&filetype=SHP')
    
    # Correct Buffer
    lab1_buffer_correct = rivers.buffer(500)
    
    # Simulate Trap
    rivers_4326 = rivers.to_crs(epsg=4326)
    lab1_buffer_wrong = rivers_4326.buffer(500)
    
    # Visualization (Side-by-side)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
    lab1_buffer_correct.head(50).plot(ax=ax1, color='cyan', alpha=0.5)
    rivers.head(50).plot(ax=ax1, color='blue')
    ax1.set_title('Correct Buffer (EPSG:3826, 500m)')

    lab1_buffer_wrong.head(50).plot(ax=ax2, color='red', alpha=0.5)
    rivers_4326.head(50).plot(ax=ax2, color='blue')
    ax2.set_title('Wrong Buffer (EPSG:4326, 500 degrees)')
    plt.tight_layout()
    plt.savefig("outputs/lab1_buffer_comparison.png")
    print("Saved Lab 1 comparison plot to outputs/lab1_buffer_comparison.png")

    # Save to GeoJSON and HTML
    os.makedirs("data", exist_ok=True)
    lab1_buffer_gdf = gpd.GeoDataFrame(geometry=lab1_buffer_correct, crs='EPSG:3826')
    lab1_buffer_gdf.to_file("data/river_buffer_500m.geojson", driver="GeoJSON")

    rivers_100_4326 = rivers.head(100).to_crs(epsg=4326)
    buffer_100_4326 = lab1_buffer_gdf.head(100).to_crs(epsg=4326)

    m2 = rivers_100_4326.explore(color="blue")
    m2 = buffer_100_4326.explore(m=m2, color="cyan", style_kwds={"fillOpacity": 0.4})
    m2.save("outputs/lab1_river_buffer_map.html")
    print("Saved Lab 1 map to outputs/lab1_river_buffer_map.html\n")

    # ==========================================
    # Lab 2 — Spatial Join: Shelter Flood Risk
    # ==========================================
    print("Running Lab 2: Shelter Flood Risk Analysis...")
    try:
        shelters = ox.features_from_place("Da'an District, Taipei, Taiwan", tags={'amenity': 'shelter'})
        print(f"Downloaded {len(shelters)} shelters via OSMnx.")
    except Exception:
        print("OSMnx failed. Creating 30 random fake shelters...")
        np.random.seed(114)
        lons = np.random.uniform(121.49, 121.58, 30)
        lats = np.random.uniform(25.01, 25.08, 30)
        caps = np.random.randint(50, 500, 30)
        shelters = gpd.GeoDataFrame(
            {'shelter_id': range(30), 'capacity': caps},
            geometry=gpd.points_from_xy(lons, lats),
            crs='EPSG:4326'
        )

    # Reproject matching buffer CRS
    shelters_3826 = shelters.to_crs(epsg=3826) 
    
    # Sjoin
    at_risk_shelters = gpd.sjoin(shelters_3826, lab1_buffer_gdf, predicate='within')
    
    if 'capacity' in at_risk_shelters.columns:
        total_risk_capacity = at_risk_shelters['capacity'].sum()
        print(f"Shelters at risk: {len(at_risk_shelters)} / {len(shelters)} (Total Capacity: {total_risk_capacity})")
    else:
        print(f"Shelters at risk: {len(at_risk_shelters)} / {len(shelters)}")

    # Deduplication check
    if len(at_risk_shelters) > len(shelters):
        print("One-to-many relationship detected. Dropping duplicates...")
        # Fallback to geometry as string if shelter_id doesn't exist
        if 'shelter_id' in at_risk_shelters.columns:
            at_risk_shelters = at_risk_shelters.drop_duplicates(subset=['shelter_id'])
        else:
            at_risk_shelters['geom_str'] = at_risk_shelters.geometry.astype(str)
            at_risk_shelters = at_risk_shelters.drop_duplicates(subset=['geom_str']).drop(columns=['geom_str'])

    # Visualize Lab 2
    shelters_4326 = shelters.to_crs(epsg=4326)
    at_risk_4326 = at_risk_shelters.to_crs(epsg=4326)
    
    # Identify safe shelters by filtering out the at-risk ones
    safe_4326 = shelters_4326[~shelters_4326.index.isin(at_risk_4326.index)]

    m3 = taipei_townships.explore(color="lightgray", style_kwds={"fillOpacity": 0.2})
    m3 = rivers_100_4326.explore(m=m3, color="blue")
    m3 = buffer_100_4326.explore(m=m3, color="cyan", style_kwds={"fillOpacity": 0.3})
    
    if not at_risk_4326.empty:
        m3 = at_risk_4326.explore(m=m3, color="red", marker_kwds={"radius": 6})
    if not safe_4326.empty:
        m3 = safe_4326.explore(m=m3, color="green", marker_kwds={"radius": 6})
        
    m3.save("outputs/lab2_shelter_risk_map.html")
    print("Saved Lab 2 map to outputs/lab2_shelter_risk_map.html")
    print("Script execution complete!")

if __name__ == "__main__":
    main()