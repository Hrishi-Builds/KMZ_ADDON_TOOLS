import xml.etree.ElementTree as ET
import zipfile
import tempfile
import os
from pathlib import Path
import re

class KMLProcessor:
    def __init__(self):
        self.original_paths = {}
        self.namespaces = {
            'kml': 'http://www.opengis.net/kml/2.2'
        }
    
    def process_kmz(self, file_path):
        """Process KMZ file and extract folder structure with paths"""
        folder_structure = {}
        
        with zipfile.ZipFile(file_path, 'r') as kmz:
            # Find KML files in the archive
            kml_files = [f for f in kmz.namelist() if f.lower().endswith('.kml')]
            
            if not kml_files:
                raise ValueError("No KML files found in KMZ archive")
            
            # Process each KML file
            for kml_file in kml_files:
                with kmz.open(kml_file) as kml_content:
                    kml_data = kml_content.read()
                    folder_data = self._parse_kml_content(kml_data)
                    folder_structure.update(folder_data)
        
        return folder_structure
    
    def process_kml(self, file_path):
        """Process KML file and extract folder structure with paths"""
        with open(file_path, 'rb') as f:
            kml_data = f.read()
        
        return self._parse_kml_content(kml_data)
    
    def _parse_kml_content(self, kml_data):
        """Parse KML content and extract paths organized by folders"""
        try:
            root = ET.fromstring(kml_data)
        except ET.ParseError as e:
            raise ValueError(f"Invalid KML format: {str(e)}")
        
        folder_structure = {}
        self.original_paths = {}
        
        # Find all folders and placemarks
        self._extract_folders_recursive(root, folder_structure, "Root")
        
        # Store original paths for visualization
        self.original_paths = {k: v.copy() for k, v in folder_structure.items()}
        
        return folder_structure
    
    def _extract_folders_recursive(self, element, folder_structure, current_folder):
        """Recursively extract folders and their paths"""
        # Check if this element is a folder
        if self._is_folder(element):
            folder_name = self._get_element_name(element) or f"Folder_{len(folder_structure)}"
            folder_structure[folder_name] = []
            current_folder = folder_name
        
        # Check if this element is a placemark with a path
        if self._is_placemark_with_path(element):
            path_coordinates = self._extract_path_coordinates(element)
            if path_coordinates and len(path_coordinates) >= 2:
                if current_folder not in folder_structure:
                    folder_structure[current_folder] = []
                folder_structure[current_folder].append(path_coordinates)
        
        # Recursively process child elements
        for child in element:
            self._extract_folders_recursive(child, folder_structure, current_folder)
    
    def _is_folder(self, element):
        """Check if element is a folder"""
        tag_name = self._get_tag_name(element.tag)
        return tag_name == 'Folder'
    
    def _is_placemark_with_path(self, element):
        """Check if element is a placemark containing a path"""
        tag_name = self._get_tag_name(element.tag)
        if tag_name != 'Placemark':
            return False
        
        # Check if it contains LineString coordinates
        for child in element.iter():
            child_tag = self._get_tag_name(child.tag)
            if child_tag == 'LineString':
                return True
        return False
    
    def _get_element_name(self, element):
        """Extract name from element"""
        for child in element:
            if self._get_tag_name(child.tag) == 'name':
                return child.text
        return None
    
    def _extract_path_coordinates(self, placemark):
        """Extract coordinates from a placemark containing a LineString"""
        coordinates = []
        
        for element in placemark.iter():
            tag_name = self._get_tag_name(element.tag)
            if tag_name == 'coordinates':
                coord_text = element.text
                if coord_text:
                    coordinates = self._parse_coordinates(coord_text.strip())
                break
        
        return coordinates
    
    def _parse_coordinates(self, coord_text):
        """Parse coordinate string into list of [lon, lat, elevation] tuples"""
        coordinates = []
        
        # Split by whitespace and newlines
        coord_parts = re.split(r'\s+', coord_text.strip())
        
        for part in coord_parts:
            if not part:
                continue
            
            # Split by comma
            values = part.split(',')
            if len(values) >= 2:
                try:
                    lon = float(values[0])
                    lat = float(values[1])
                    elevation = float(values[2]) if len(values) > 2 else 0.0
                    coordinates.append([lon, lat, elevation])
                except ValueError:
                    continue
        
        return coordinates
    
    def _get_tag_name(self, tag):
        """Extract tag name without namespace"""
        if '}' in tag:
            return tag.split('}')[1]
        return tag
    
    def get_original_paths(self):
        """Return the original paths for visualization"""
        return self.original_paths
