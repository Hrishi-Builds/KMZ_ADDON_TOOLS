import zipfile
import tempfile
import os
from pathlib import Path
import xml.etree.ElementTree as ET
import math
from typing import List, Tuple, Dict

def calculate_statistics(path: List[Tuple[float, float, float]]) -> float:
    """
    Calculate the total length of a path using Haversine formula
    
    Args:
        path: List of coordinates as (longitude, latitude, elevation) tuples
        
    Returns:
        Total path length in kilometers
    """
    if len(path) < 2:
        return 0.0
    
    total_length = 0.0
    earth_radius_km = 6371.0
    
    for i in range(len(path) - 1):
        lon1, lat1, _ = path[i]
        lon2, lat2, _ = path[i + 1]
        
        # Convert to radians
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Haversine formula
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = (math.sin(dlat / 2) ** 2 + 
             math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2)
        c = 2 * math.asin(math.sqrt(a))
        
        distance = earth_radius_km * c
        total_length += distance
    
    return total_length

def create_download_zip(merged_paths: Dict[str, List[Tuple[float, float, float]]], 
                       original_data: Dict[str, List[List[Tuple[float, float, float]]]]) -> bytes:
    """
    Create a KMZ file containing the merged paths organized by folders
    
    Args:
        merged_paths: Dictionary of folder_name -> merged_path
        original_data: Original folder structure for reference
        
    Returns:
        Bytes of the KMZ file
    """
    # Create KML content
    kml_content = generate_kml_content(merged_paths)
    
    # Create temporary directory for KMZ creation
    with tempfile.TemporaryDirectory() as temp_dir:
        # Write KML file
        kml_path = os.path.join(temp_dir, "merged_paths.kml")
        with open(kml_path, 'w', encoding='utf-8') as f:
            f.write(kml_content)
        
        # Create KMZ archive
        kmz_path = os.path.join(temp_dir, "merged_paths.kmz")
        with zipfile.ZipFile(kmz_path, 'w', zipfile.ZIP_DEFLATED) as kmz:
            kmz.write(kml_path, "merged_paths.kml")
        
        # Read KMZ file as bytes
        with open(kmz_path, 'rb') as f:
            return f.read()

def generate_kml_content(merged_paths: Dict[str, List[Tuple[float, float, float]]]) -> str:
    """
    Generate KML content for merged paths
    
    Args:
        merged_paths: Dictionary of folder_name -> merged_path
        
    Returns:
        KML content as string
    """
    # Create root KML element
    kml = ET.Element("kml", xmlns="http://www.opengis.net/kml/2.2")
    document = ET.SubElement(kml, "Document")
    
    # Add document name
    name = ET.SubElement(document, "name")
    name.text = "Merged Paths"
    
    # Create styles for different folders
    colors = ['ff0000ff', 'ffff0000', 'ff00ff00', 'ffff00ff', 'ff00ffff', 
              'ffffff00', 'ff800080', 'ff008000', 'ff800000', 'ff000080']
    
    for i, (folder_name, _) in enumerate(merged_paths.items()):
        style = ET.SubElement(document, "Style", id=f"style_{i}")
        line_style = ET.SubElement(style, "LineStyle")
        color = ET.SubElement(line_style, "color")
        color.text = colors[i % len(colors)]
        width = ET.SubElement(line_style, "width")
        width.text = "3"
    
    # Add folders with merged paths
    for i, (folder_name, merged_path) in enumerate(merged_paths.items()):
        if not merged_path:
            continue
        
        # Create folder
        folder = ET.SubElement(document, "Folder")
        folder_name_elem = ET.SubElement(folder, "name")
        folder_name_elem.text = f"{folder_name} (Merged)"
        
        # Create placemark for merged path
        placemark = ET.SubElement(folder, "Placemark")
        placemark_name = ET.SubElement(placemark, "name")
        placemark_name.text = f"Merged Path - {folder_name}"
        
        # Add style reference
        style_url = ET.SubElement(placemark, "styleUrl")
        style_url.text = f"#style_{i}"
        
        # Create LineString
        line_string = ET.SubElement(placemark, "LineString")
        coordinates = ET.SubElement(line_string, "coordinates")
        
        # Add coordinates
        coord_strings = []
        for lon, lat, elevation in merged_path:
            coord_strings.append(f"{lon:.14f},{lat:.14f},{elevation:.1f}")
        
        coordinates.text = " ".join(coord_strings)
    
    # Convert to string
    rough_string = ET.tostring(kml, encoding='unicode')
    
    # Add XML declaration
    kml_content = '<?xml version="1.0" encoding="UTF-8"?>\n' + rough_string
    
    return kml_content

def format_coordinate(coord: Tuple[float, float, float]) -> str:
    """
    Format a coordinate for display
    
    Args:
        coord: Coordinate as (longitude, latitude, elevation)
        
    Returns:
        Formatted coordinate string
    """
    lon, lat, elevation = coord
    return f"({lat:.6f}, {lon:.6f}, {elevation:.1f}m)"

def validate_kml_file(file_content: bytes) -> bool:
    """
    Validate if the file content is valid KML
    
    Args:
        file_content: Raw file content
        
    Returns:
        True if valid KML, False otherwise
    """
    try:
        root = ET.fromstring(file_content)
        # Check if root element has KML namespace or is named 'kml'
        return 'kml' in root.tag.lower()
    except ET.ParseError:
        return False

def extract_bounds(paths: Dict[str, List[Tuple[float, float, float]]]) -> Tuple[float, float, float, float]:
    """
    Extract bounding box from all paths
    
    Args:
        paths: Dictionary of paths
        
    Returns:
        (min_lat, max_lat, min_lon, max_lon)
    """
    all_coords = []
    for path_list in paths.values():
        if isinstance(path_list[0], list):  # Handle nested structure
            for path in path_list:
                all_coords.extend(path)
        else:
            all_coords.extend(path_list)
    
    if not all_coords:
        return 0, 0, 0, 0
    
    lats = [coord[1] for coord in all_coords]
    lons = [coord[0] for coord in all_coords]
    
    return min(lats), max(lats), min(lons), max(lons)
