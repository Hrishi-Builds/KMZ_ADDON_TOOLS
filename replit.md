# KML Path Merger

## Overview

KML Path Merger is a Streamlit web application that processes KML and KMZ files to merge fragmented path segments into continuous paths. The application organizes paths by folder structure and uses distance-based optimization to intelligently connect path segments. Users can upload geospatial files, visualize paths on an interactive map, and download merged results.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Streamlit Framework**: Web-based interface using Streamlit for rapid development and deployment
- **Interactive Mapping**: Folium integration with streamlit-folium for map visualization and interaction
- **Component Layout**: Multi-column layout with sidebar for controls and main area for content display
- **Session State Management**: Streamlit session state for maintaining data across user interactions

### Backend Architecture
- **Modular Design**: Separated into specialized processors (KMLProcessor, PathMerger) and utilities
- **File Processing Pipeline**: 
  - KML/KMZ file parsing using XML ElementTree
  - Coordinate extraction and organization by folder structure
  - Path segment merging using distance-based algorithms
- **Geospatial Calculations**: Haversine formula implementation for accurate distance calculations between GPS coordinates
- **Data Structures**: Dictionary-based storage for folder hierarchies and coordinate lists

### Core Components
- **KMLProcessor**: Handles KML/KMZ file parsing and folder structure extraction
- **PathMerger**: Implements distance-based optimization for connecting path segments
- **Utils Module**: Provides statistical calculations and file export functionality
- **Main App**: Orchestrates user interface and component integration

### Data Processing Flow
1. File upload and format detection (KML vs KMZ)
2. XML parsing and coordinate extraction
3. Folder-based organization of path segments
4. Distance-based merging algorithm application
5. Interactive visualization and export preparation

## External Dependencies

### Core Libraries
- **Streamlit**: Web application framework and UI components
- **Folium**: Interactive map generation and geospatial visualization
- **streamlit-folium**: Streamlit-Folium integration for map embedding
- **Pandas**: Data manipulation and analysis (minimal usage)
- **xml.etree.ElementTree**: XML parsing for KML file processing

### Python Standard Libraries
- **zipfile**: KMZ archive handling
- **tempfile**: Temporary file management
- **pathlib**: File system path operations
- **math**: Geospatial distance calculations
- **uuid**: Unique identifier generation
- **os/shutil**: File system operations

### File Format Support
- **KML Files**: Direct XML-based geospatial data processing
- **KMZ Files**: Compressed KML archive handling
- **Export Formats**: ZIP archive creation for download functionality