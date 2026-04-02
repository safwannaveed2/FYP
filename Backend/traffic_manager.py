import os
import pickle
import numpy as np
import pandas as pd
import networkx as nx
import folium
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TrafficManager:
    def __init__(self, model_path, graph_path):
        self.model = None
        self.graph = None
        
        try:
            with open(model_path, 'rb') as f:
                self.model = pickle.load(f)
            logger.info("Model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            
        try:
            self.graph = nx.read_graphml(graph_path)
            # Ensure label types
            self.graph = nx.convert_node_labels_to_integers(self.graph, label_attribute='osmid')
            for u, v, k, data in self.graph.edges(data=True, keys=True):
                if 'length' in data and type(data['length']) == str:
                    try:
                        self.graph[u][v][k]['length'] = float(data['length'])
                    except:
                        self.graph[u][v][k]['length'] = 10.0
            logger.info("GraphML loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load GraphML: {e}")

    def predict_traffic(self, features):
        if not self.model:
            raise Exception("Model not loaded.")
        df = pd.DataFrame([features])
        volume = self.model.predict(df)[0]
        if volume < 3000:
            level = "Low"
        elif volume < 6000:
            level = "Medium"
        else:
            level = "High"
        return float(volume), level

    def get_map_html(self, traffic_volume: float, route_coords=None):
        if not self.graph:
            return "<div><p>Graph data not loaded. Please verify volume mappings and GraphML file.</p></div>"
            
        try:
            nodes = self.graph.nodes(data=True)
            lats = [float(data['y']) for n, data in nodes if 'y' in data]
            lons = [float(data['x']) for n, data in nodes if 'x' in data]
            center_lat, center_lon = np.mean(lats), np.mean(lons)
        except:
            center_lat, center_lon = 24.8193, 67.0253
            
        m = folium.Map(location=[center_lat, center_lon], zoom_start=14, tiles='CartoDB dark_matter')
        
        congestion_proba = min(traffic_volume / 10000.0, 0.9)
        
        # Color edges
        for u, v, k, data in self.graph.edges(data=True, keys=True):
            try:
                u_node = self.graph.nodes[u]
                v_node = self.graph.nodes[v]
                u_coords = (float(u_node['y']), float(u_node['x']))
                v_coords = (float(v_node['y']), float(v_node['x']))
                
                r = np.random.rand()
                if r < congestion_proba:
                    color = "#ef4444" # High red
                    weight = 3
                elif r < congestion_proba + 0.2:
                    color = "#f97316" # Medium orange
                    weight = 2
                else:
                    color = "#22c55e" # Low green
                    weight = 1
                    
                folium.PolyLine(
                    locations=[u_coords, v_coords],
                    color=color,
                    weight=weight,
                    opacity=0.6,
                ).add_to(m)
            except Exception:
                continue

        if route_coords:
            folium.PolyLine(
                locations=route_coords,
                color="#3b82f6", # Blue route
                weight=6,
                opacity=0.9,
            ).add_to(m)
            folium.Marker(route_coords[0], popup="Start", icon=folium.Icon(color='green')).add_to(m)
            folium.Marker(route_coords[-1], popup="End", icon=folium.Icon(color='red')).add_to(m)
            
        return m.get_root().render()

    def calculate_route(self, start_lat, start_lon, end_lat, end_lon):
        if not self.graph:
            raise Exception("Graph not loaded.")
        import osmnx as ox
        orig_node_id = ox.distance.nearest_nodes(self.graph, start_lon, start_lat)
        dest_node_id = ox.distance.nearest_nodes(self.graph, end_lon, end_lat)
        route = nx.shortest_path(self.graph, orig_node_id, dest_node_id, weight='length')
        route_coords = []
        for node_id in route:
            node_data = self.graph.nodes[node_id]
            route_coords.append([float(node_data['y']), float(node_data['x'])])
        return route_coords
