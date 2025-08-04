import math
from typing import List, Tuple

class PathMerger:
    """Handles the merging of path segments using distance-based optimization"""
    
    def __init__(self):
        self.earth_radius_km = 6371.0
    
    def merge_segments(self, segments: List[List[Tuple[float, float, float]]]) -> List[Tuple[float, float, float]]:
        """
        Merge multiple path segments into a single continuous path
        
        Args:
            segments: List of path segments, each containing coordinates [lon, lat, elevation]
            
        Returns:
            Single merged path as list of coordinates
        """
        if not segments:
            return []
        
        if len(segments) == 1:
            return segments[0]
        
        # Start with the first segment
        merged_path = segments[0].copy()
        remaining_segments = segments[1:].copy()
        
        # Keep track of which segments have been reversed
        segment_directions = [False]  # False = forward, True = reversed
        
        while remaining_segments:
            # Find the best next segment to append
            best_segment_idx, should_reverse = self._find_best_next_segment(
                merged_path, remaining_segments
            )
            
            # Get the best segment
            next_segment = remaining_segments.pop(best_segment_idx)
            
            # Reverse if necessary
            if should_reverse:
                next_segment = next_segment[::-1]
            
            # Append to merged path (skip first coordinate to avoid duplication)
            merged_path.extend(next_segment[1:])
            segment_directions.append(should_reverse)
        
        return merged_path
    
    def _find_best_next_segment(self, current_path: List[Tuple[float, float, float]], 
                               remaining_segments: List[List[Tuple[float, float, float]]]) -> Tuple[int, bool]:
        """
        Find the best segment to append next and determine if it should be reversed
        
        Returns:
            (segment_index, should_reverse)
        """
        if not current_path or not remaining_segments:
            return 0, False
        
        current_end = current_path[-1]
        best_distance = float('inf')
        best_segment_idx = 0
        best_reverse = False
        
        for i, segment in enumerate(remaining_segments):
            if not segment:
                continue
            
            # Calculate distance to start of segment (forward direction)
            distance_to_start = self._calculate_distance(current_end, segment[0])
            
            # Calculate distance to end of segment (reverse direction)
            distance_to_end = self._calculate_distance(current_end, segment[-1])
            
            # Choose the shorter distance
            if distance_to_start < distance_to_end:
                if distance_to_start < best_distance:
                    best_distance = distance_to_start
                    best_segment_idx = i
                    best_reverse = False
            else:
                if distance_to_end < best_distance:
                    best_distance = distance_to_end
                    best_segment_idx = i
                    best_reverse = True
        
        return best_segment_idx, best_reverse
    
    def _calculate_distance(self, coord1: Tuple[float, float, float], 
                          coord2: Tuple[float, float, float]) -> float:
        """
        Calculate distance between two coordinates using Haversine formula
        
        Args:
            coord1, coord2: Coordinates as (longitude, latitude, elevation)
            
        Returns:
            Distance in kilometers
        """
        lon1, lat1, _ = coord1
        lon2, lat2, _ = coord2
        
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
        
        return self.earth_radius_km * c
    
    def calculate_path_length(self, path: List[Tuple[float, float, float]]) -> float:
        """
        Calculate total length of a path
        
        Args:
            path: List of coordinates
            
        Returns:
            Total path length in kilometers
        """
        if len(path) < 2:
            return 0.0
        
        total_length = 0.0
        for i in range(len(path) - 1):
            total_length += self._calculate_distance(path[i], path[i + 1])
        
        return total_length
    
    def get_path_statistics(self, original_segments: List[List[Tuple[float, float, float]]], 
                          merged_path: List[Tuple[float, float, float]]) -> dict:
        """
        Calculate statistics comparing original segments to merged path
        
        Returns:
            Dictionary with statistics
        """
        original_total_length = sum(self.calculate_path_length(segment) for segment in original_segments)
        merged_length = self.calculate_path_length(merged_path)
        
        total_coordinates = sum(len(segment) for segment in original_segments)
        merged_coordinates = len(merged_path)
        
        return {
            'original_segments': len(original_segments),
            'merged_segments': 1,
            'original_total_length_km': original_total_length,
            'merged_length_km': merged_length,
            'length_difference_km': abs(merged_length - original_total_length),
            'original_coordinates': total_coordinates,
            'merged_coordinates': merged_coordinates,
            'coordinate_reduction': total_coordinates - merged_coordinates
        }
