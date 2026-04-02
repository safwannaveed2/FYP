import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import pickle
import os
import networkx as nx

import osmnx as ox

os.makedirs('Backend', exist_ok=True)
os.makedirs('Frontend', exist_ok=True)

print("Generating mock data and model...")
n_samples = 1000
np.random.seed(42)

X = pd.DataFrame({
    'temperature': np.random.uniform(10, 45, n_samples),
    'rain': np.random.uniform(0, 50, n_samples),
    'snow': np.random.uniform(0, 5, n_samples),
    'clouds': np.random.uniform(0, 100, n_samples),
    'hour': np.random.randint(0, 24, n_samples),
    'day': np.random.randint(1, 31, n_samples),
    'month': np.random.randint(1, 13, n_samples),
    'day_of_week': np.random.randint(0, 7, n_samples)
})
y = 1000 + X['hour'] * 150 + X['rain'] * -20 + X['clouds'] * 10 + np.random.normal(0, 500, n_samples)
y = np.clip(y, 100, 10000)

model = RandomForestRegressor(n_estimators=50, random_state=42)
model.fit(X, y)

with open('model.pkl', 'wb') as f:
    pickle.dump(model, f)
print("Saved model.pkl")

print("Downloading Karachi road network subset...")
try:
    # Use a point in Clifton, Karachi with a 1.5km radius
    G = ox.graph_from_point((24.8193, 67.0253), dist=1500, network_type='drive')
    ox.save_graphml(G, filepath='karachi_map.graphml')
    print("Saved karachi_map.graphml (Point radius)")
except Exception as e:
    print(f"Fallback failed: {e}")
    print("Creating a dummy GraphML file...")
    G = nx.fast_gnp_random_graph(20, 0.2)
    nx.write_graphml(G, 'karachi_map.graphml')
    print("Saved mock karachi_map.graphml")
