import dash
from dash import dcc, html, Input, Output
import dash_daq as daq
import folium
from folium.plugins import AntPath
import numpy as np

app = dash.Dash(__name__)

# Ecuaciones principales del capítulo 17
def free_space_loss(distance, frequency):
    """
    Pérdida en espacio libre (FSPL)
    FSPL(dB) = 20log10(d) + 20log10(f) + 20log10(4π/c)
    donde d en metros, f en Hz
    """
    c = 3e8  # Velocidad de la luz
    return 20 * np.log10(distance) + 20 * np.log10(frequency) + 20 * np.log10(4 * np.pi / c)

def fresnel_zone(distance, frequency, n=1):
    """
    Radio de la primera zona de Fresnel
    r = sqrt((n * λ * d1 * d2)/(d1 + d2))
    """
    lambda_ = 3e8 / frequency
    d1 = d2 = distance/2  # Para punto medio
    return np.sqrt((n * lambda_ * d1 * d2)/(d1 + d2))

def earth_curvature(distance):
    """
    Corrección por curvatura terrestre (k=4/3)
    h = (d^2)/(2 * k * R)
    donde R=6371 km (radio terrestre)
    """
    R = 6371e3  # Radio terrestre en metros
    k = 4/3
    return (distance**2) / (2 * k * R)

app.layout = html.Div([
    html.H1("Calculadora de Línea de Transmisión"),
    
    html.Div([
        html.Label("Distancia (km)"),
        dcc.Input(id="distance", type="number", value=10),
        
        html.Label("Frecuencia (MHz)"),
        dcc.Input(id="frequency", type="number", value=2400),
        
        html.Label("Altura Antena 1 (m)"),
        dcc.Input(id="h1", type="number", value=30),
        
        html.Label("Altura Antena 2 (m)"),
        dcc.Input(id="h2", type="number", value=30),
        
        html.Label("Latitud Punto 1"),
        dcc.Input(id="lat1", type="number", value=4.4393224),
        
        html.Label("Longitud Punto 1"),
        dcc.Input(id="lon1", type="number", value=-74.0198051),
        
        html.Label("Latitud Punto 2"),
        dcc.Input(id="lat2", type="number", value=3.5667735),
        
        html.Label("Longitud Punto 2"),
        dcc.Input(id="lon2", type="number", value=-73.7175648),
    ], style={'columnCount': 2}),
    
    html.Button('Calcular', id='calculate', n_clicks=0),
    
    html.Div(id='output-results'),
    
    html.H3("Visualización de Trayectoria"),
    html.Iframe(id='map', style={'width': '100%', 'height': '500px'})
])

@app.callback(
    [Output('output-results', 'children'),
     Output('map', 'srcDoc')],
    [Input('calculate', 'n_clicks')],
    [dash.dependencies.State(s, 'value') for s in [
        'distance', 'frequency', 'h1', 'h2', 
        'lat1', 'lon1', 'lat2', 'lon2'
    ]]
)
def update_output(n_clicks, distance, freq, h1, h2, lat1, lon1, lat2, lon2):
    distance_m = distance * 1000
    freq_hz = freq * 1e6
    
    # Cálculos principales
    fspl = free_space_loss(distance_m, freq_hz)
    fresnel = fresnel_zone(distance_m, freq_hz)
    curvature = earth_curvature(distance_m)
    clearance = (h1 + h2) - curvature
    
    # Crear mapa
    m = folium.Map(location=[(lat1+lat2)/2, (lon1+lon2)/2], zoom_start=6)
    AntPath(
        locations=[[lat1, lon1], [lat2, lon2]],
        color='red',
        weight=3
    ).add_to(m)
    
    results = html.Div([
        html.H4("Resultados:"),
        html.P(f"Pérdida en espacio libre: {fspl:.2f} dB"),
        html.P(f"Radio primera zona Fresnel: {fresnel:.2f} m"),
        html.P(f"Curvatura terrestre: {curvature:.2f} m"),
        html.P(f"Despeje mínimo requerido: {clearance:.2f} m"),
        html.P("Condición de despeje: " + 
              ("✅ Satisfecho" if clearance > fresnel else "❌ No satisfecho"))
    ])
    
    return results, m._repr_html_()

if __name__ == '__main__':
    app.run(debug=True)