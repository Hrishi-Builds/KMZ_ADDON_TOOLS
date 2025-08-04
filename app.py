import streamlit as st
import zipfile
import tempfile
import os
import shutil
from pathlib import Path
import folium
from streamlit_folium import st_folium
import pandas as pd
import uuid
from kml_processor import KMLProcessor
from path_merger import PathMerger
from utils import create_download_zip, calculate_statistics

# Set page config
st.set_page_config(
    page_title="KML Path Merger",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'processed_data' not in st.session_state:
    st.session_state.processed_data = None
if 'folder_selections' not in st.session_state:
    st.session_state.folder_selections = {}
if 'original_paths' not in st.session_state:
    st.session_state.original_paths = {}
if 'merged_paths' not in st.session_state:
    st.session_state.merged_paths = {}

def main():
    st.title("🗺️ KML/KMZ Path Merger")
    st.markdown("Upload KML or KMZ files to merge path segments into continuous paths by folder")
    
    # Sidebar for file upload and controls
    with st.sidebar:
        st.header("📁 File Upload")
        uploaded_file = st.file_uploader(
            "Choose a KML or KMZ file",
            type=['kml', 'kmz'],
            help="Upload a KML or KMZ file containing path segments organized in folders"
        )
        
        if uploaded_file is not None:
            process_uploaded_file(uploaded_file)
    
    # Main content area
    col1, col2 = st.columns([1, 2])
    
    with col1:
        display_folder_selection()
    
    with col2:
        display_map_visualization()
    
    # Processing and download section
    display_processing_section()

def process_uploaded_file(uploaded_file):
    """Process the uploaded KML or KMZ file"""
    try:
        with st.spinner("Processing uploaded file..."):
            processor = KMLProcessor()
            
            # Create temporary directory
            with tempfile.TemporaryDirectory() as temp_dir:
                file_path = os.path.join(temp_dir, uploaded_file.name)
                
                # Save uploaded file
                with open(file_path, 'wb') as f:
                    f.write(uploaded_file.getbuffer())
                
                # Process file based on extension
                if uploaded_file.name.lower().endswith('.kmz'):
                    folder_structure = processor.process_kmz(file_path)
                else:
                    folder_structure = processor.process_kml(file_path)
                
                # Store processed data
                st.session_state.processed_data = folder_structure
                st.session_state.original_paths = processor.get_original_paths()
                
                # Initialize folder selections
                for folder_name in folder_structure.keys():
                    if folder_name not in st.session_state.folder_selections:
                        st.session_state.folder_selections[folder_name] = True
                
                st.success(f"✅ Successfully processed {uploaded_file.name}")
                st.info(f"Found {len(folder_structure)} folders with path segments")
                
    except Exception as e:
        st.error(f"❌ Error processing file: {str(e)}")

def display_folder_selection():
    """Display folder structure with selection checkboxes"""
    st.header("📂 Folder Structure")
    
    if st.session_state.processed_data is None:
        st.info("👆 Upload a KML/KMZ file to see folder structure")
        return
    
    st.markdown("Select folders to process:")
    
    # Select/Deselect all buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ Select All"):
            for folder_name in st.session_state.processed_data.keys():
                st.session_state.folder_selections[folder_name] = True
            st.rerun()
    
    with col2:
        if st.button("❌ Deselect All"):
            for folder_name in st.session_state.processed_data.keys():
                st.session_state.folder_selections[folder_name] = False
            st.rerun()
    
    # Display folder tree with checkboxes
    for folder_name, segments in st.session_state.processed_data.items():
        selected = st.checkbox(
            f"📁 {folder_name}",
            value=st.session_state.folder_selections.get(folder_name, True),
            key=f"folder_{folder_name}"
        )
        st.session_state.folder_selections[folder_name] = selected
        
        if selected:
            with st.expander(f"View segments in {folder_name} ({len(segments)} segments)"):
                for i, segment in enumerate(segments):
                    st.write(f"**Segment {i+1}:** {len(segment)} coordinates")
                    if len(segment) > 0:
                        start_coord = segment[0]
                        end_coord = segment[-1]
                        st.write(f"  Start: {start_coord[1]:.6f}, {start_coord[0]:.6f}")
                        st.write(f"  End: {end_coord[1]:.6f}, {end_coord[0]:.6f}")

def display_map_visualization():
    """Display interactive map with paths"""
    st.header("🗺️ Path Visualization")
    
    if st.session_state.processed_data is None:
        st.info("Upload a file to see path visualization")
        return
    
    # Create map centered on all paths
    all_coords = []
    for folder_paths in st.session_state.original_paths.values():
        for path in folder_paths:
            all_coords.extend(path)
    
    if not all_coords:
        st.warning("No coordinates found in the uploaded file")
        return
    
    # Calculate map center
    center_lat = sum(coord[1] for coord in all_coords) / len(all_coords)
    center_lon = sum(coord[0] for coord in all_coords) / len(all_coords)
    
    # Create folium map
    m = folium.Map(location=[center_lat, center_lon], zoom_start=12)
    
    # Color palette for folders
    colors = ['red', 'blue', 'green', 'purple', 'orange', 'darkred', 'lightred', 
              'beige', 'darkblue', 'darkgreen', 'cadetblue', 'darkpurple', 'white', 
              'pink', 'lightblue', 'lightgreen', 'gray', 'black', 'lightgray']
    
    # Display original paths
    color_idx = 0
    for folder_name, paths in st.session_state.original_paths.items():
        if not st.session_state.folder_selections.get(folder_name, False):
            continue
            
        folder_color = colors[color_idx % len(colors)]
        color_idx += 1
        
        for i, path in enumerate(paths):
            if len(path) >= 2:
                # Convert coordinates for folium (lat, lon)
                folium_coords = [[coord[1], coord[0]] for coord in path]
                
                folium.PolyLine(
                    folium_coords,
                    color=folder_color,
                    weight=3,
                    opacity=0.7,
                    popup=f"{folder_name} - Segment {i+1}"
                ).add_to(m)
    
    # Display merged paths if available
    if st.session_state.merged_paths:
        for folder_name, merged_path in st.session_state.merged_paths.items():
            if not st.session_state.folder_selections.get(folder_name, False):
                continue
                
            if len(merged_path) >= 2:
                folium_coords = [[coord[1], coord[0]] for coord in merged_path]
                
                folium.PolyLine(
                    folium_coords,
                    color='black',
                    weight=5,
                    opacity=0.9,
                    popup=f"{folder_name} - MERGED PATH"
                ).add_to(m)
    
    # Display map
    map_data = st_folium(m, width=700, height=500)

def display_processing_section():
    """Display processing controls and results"""
    if st.session_state.processed_data is None:
        return
    
    st.header("⚙️ Processing & Export")
    
    # Check if any folders are selected
    selected_folders = [name for name, selected in st.session_state.folder_selections.items() if selected]
    
    if not selected_folders:
        st.warning("⚠️ Please select at least one folder to process")
        return
    
    st.info(f"📊 Selected {len(selected_folders)} folders for processing")
    
    # Process button
    if st.button("🔄 Merge Selected Paths", type="primary"):
        merge_selected_paths(selected_folders)
    
    # Display statistics if paths have been merged
    if st.session_state.merged_paths:
        display_statistics()
    
    # Download section
    if st.session_state.merged_paths:
        display_download_section()

def merge_selected_paths(selected_folders):
    """Merge paths for selected folders"""
    merger = PathMerger()
    merged_results = {}
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for i, folder_name in enumerate(selected_folders):
        status_text.text(f"Processing folder: {folder_name}")
        
        # Get segments for this folder
        segments = st.session_state.processed_data[folder_name]
        
        if len(segments) < 2:
            st.warning(f"⚠️ Folder '{folder_name}' has fewer than 2 segments, skipping merge")
            merged_results[folder_name] = segments[0] if segments else []
        else:
            # Merge segments
            merged_path = merger.merge_segments(segments)
            merged_results[folder_name] = merged_path
            
            st.success(f"✅ Merged {len(segments)} segments in '{folder_name}' into 1 continuous path")
        
        # Update progress
        progress_bar.progress((i + 1) / len(selected_folders))
    
    # Store merged results
    st.session_state.merged_paths = merged_results
    
    status_text.text("✅ Processing complete!")
    st.rerun()

def display_statistics():
    """Display merge statistics"""
    st.subheader("📈 Merge Statistics")
    
    stats_data = []
    for folder_name, merged_path in st.session_state.merged_paths.items():
        original_segments = st.session_state.processed_data[folder_name]
        
        # Calculate statistics
        original_count = len(original_segments)
        merged_length = calculate_statistics(merged_path)
        total_original_length = sum(calculate_statistics(segment) for segment in original_segments)
        
        stats_data.append({
            'Folder': folder_name,
            'Original Segments': original_count,
            'Merged Segments': 1,
            'Total Length (km)': f"{merged_length:.2f}",
            'Coordinates': len(merged_path)
        })
    
    # Display as dataframe
    df = pd.DataFrame(stats_data)
    st.dataframe(df, use_container_width=True)

def display_download_section():
    """Display download options"""
    st.subheader("💾 Download Results")
    
    # Prepare download data
    download_data = create_download_zip(
        st.session_state.merged_paths,
        st.session_state.processed_data
    )
    
    if download_data:
        st.download_button(
            label="📥 Download Merged KMZ",
            data=download_data,
            file_name="merged_paths.kmz",
            mime="application/vnd.google-earth.kmz",
            help="Download the processed KMZ file with merged paths"
        )
        
        st.success("🎉 Your merged paths are ready for download!")

if __name__ == "__main__":
    main()
