import gradio as gr
import requests
import os

BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:8000")

def get_prediction(temp, rain, snow, clouds, hour, day, month, day_of_week):
    payload = {
        "temperature": temp,
        "rain": rain,
        "snow": snow,
        "clouds": clouds,
        "hour": hour,
        "day": day,
        "month": month,
        "day_of_week": day_of_week
    }
    try:
        response = requests.post(f"{BACKEND_URL}/predict", json=payload)
        response.raise_for_status()
        data = response.json()
        
        # Also grab the map for this new volume, without routing first
        map_html = get_map(0.0, 0.0, 0.0, 0.0, data["traffic_volume"])
        
        return f"{data['traffic_volume']:.2f}", data["congestion_level"], map_html
    except Exception as e:
        return "Error", str(e), f"<div><p>Error loading map: {e}</p></div>"

def get_map(start_lat, start_lon, end_lat, end_lon, traffic_volume):
    payload = {
        "start_lat": start_lat,
        "start_lon": start_lon,
        "end_lat": end_lat,
        "end_lon": end_lon,
        "traffic_volume": float(traffic_volume) if traffic_volume else 0.0
    }
    try:
        response = requests.post(f"{BACKEND_URL}/map", json=payload)
        response.raise_for_status()
        return response.json()["map_html"]
    except Exception as e:
        return f"<div><p>Error calculating route or loading map: {e}</p></div>"

def update_map_with_route(start_lat, start_lon, end_lat, end_lon, current_vol):
    try:
        current_vol = float(current_vol)
    except:
        current_vol = 0.0
    return get_map(start_lat, start_lon, end_lat, end_lon, current_vol)

theme = gr.themes.Soft(
    primary_hue="blue",
    secondary_hue="slate",
    neutral_hue="slate",
).set(
    block_title_text_weight="600",
    block_border_width="1px",
    block_shadow="0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)"
)

custom_css = """
#map_container {
    height: 600px !important;
    width: 100% !important;
}
#map_container iframe {
    height: 100% !important;
    width: 100% !important;
    border-radius: 8px !important;
    border: 1px solid #e2e8f0 !important;
}
"""

with gr.Blocks(theme=theme, title="AI Traffic Optimization", css=custom_css) as demo:
    gr.Markdown("# 🚦 AI Traffic Flow Optimization System")
    gr.Markdown("Predict traffic volume based on weather and time, and calculate optimal routes considering simulated congestion.")
    
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### 🌦️ Weather & Time Inputs")
            temp = gr.Slider(10, 45, value=30, label="Temperature (°C)")
            rain = gr.Slider(0, 50, value=0, label="Rain (mm)")
            snow = gr.Slider(0, 5, value=0, label="Snow (mm)")
            clouds = gr.Slider(0, 100, value=20, label="Clouds (%)")
            
            with gr.Row():
                hour = gr.Slider(0, 23, value=14, step=1, label="Hour")
                day = gr.Slider(1, 31, value=15, step=1, label="Day")
            with gr.Row():
                month = gr.Slider(1, 12, value=6, step=1, label="Month")
                day_of_week = gr.Slider(0, 6, value=2, step=1, label="Day of Week")
                
            predict_btn = gr.Button("🔮 Predict Traffic", variant="primary")
            
            gr.Markdown("### 📍 Route Optimization")
            with gr.Row():
                start_lat = gr.Number(value=24.8193, label="Start Lat")
                start_lon = gr.Number(value=67.0253, label="Start Lon")
            with gr.Row():
                end_lat = gr.Number(value=24.8329, label="End Lat")
                end_lon = gr.Number(value=67.0423, label="End Lon")
                
            route_btn = gr.Button("🗺️ Find Optimal Route", variant="secondary")
            
        with gr.Column(scale=2):
            gr.Markdown("### 📊 Prediction Results")
            with gr.Row():
                vol_out = gr.Textbox(label="Predicted Volume", interactive=False)
                level_out = gr.Textbox(label="Congestion Level", interactive=False)
                
            gr.Markdown("### 🗺️ Live Traffic Map")
            map_out = gr.HTML("<div><p>Press Predict or Calculate to load map</p></div>", elem_id="map_container")

    predict_btn.click(
        get_prediction,
        inputs=[temp, rain, snow, clouds, hour, day, month, day_of_week],
        outputs=[vol_out, level_out, map_out]
    )
    
    route_btn.click(
        update_map_with_route,
        inputs=[start_lat, start_lon, end_lat, end_lon, vol_out],
        outputs=map_out
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
