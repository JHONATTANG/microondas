import math
import dash
from dash import dcc, html, Input, Output

app = dash.Dash(__name__)

# Conversiones

def deg_to_rad(deg):
    return math.radians(deg)

def rad_to_deg(rad):
    return math.degrees(rad)

# Cálculo azimut, elevación y rango

def calc_az_el_range(lat_station, lon_station, lon_sat):
    R_earth = 6378.14
    H_sat = 35786.0 + R_earth

    lat_rad = deg_to_rad(lat_station)
    lon_rad = deg_to_rad(lon_station)
    lon_sat_rad = deg_to_rad(lon_sat)
    delta_lon = lon_sat_rad - lon_rad

    el = math.atan(
        (math.cos(lat_rad) * math.cos(delta_lon) - 0.1512) /
        math.sqrt(1 - (math.cos(lat_rad)**2 * math.cos(delta_lon)**2))
    )
    elevacion = rad_to_deg(el)

    az = math.atan2(
        math.sin(delta_lon),
        math.tan(lat_rad)
    )
    azimut = (rad_to_deg(az) + 360) % 360

    rango = math.sqrt(R_earth**2 + H_sat**2 - 2 * R_earth * H_sat * math.cos(el))
    return azimut, elevacion, rango

def free_space_loss(distance_km, frequency_GHz):
    return 20 * math.log10(distance_km) + 20 * math.log10(frequency_GHz) + 92.45

def C_N0(EIRP_dBW, Lfs_dB, G_T_dBK):
    return EIRP_dBW - Lfs_dB + G_T_dBK

def total_link_margin(CN0_up, CN0_down):
    CN0_up_lin = 10**(CN0_up / 10)
    CN0_down_lin = 10**(CN0_down / 10)
    CN0_total = 10 * math.log10(1 / ((1 / CN0_up_lin) + (1 / CN0_down_lin)))
    return CN0_total

def pointing_loss(theta_offset_deg, theta_3dB):
    return 12 * (theta_offset_deg / theta_3dB)**2

def rain_attenuation(is_raining, attenuation_rain_dB):
    return attenuation_rain_dB if is_raining else 0

# Layout de la app

app.layout = html.Div([
    html.H2("Calculadora de Enlace Satelital"),

    html.Div([
        html.H4("Estación Terrena Transmisora"),
        html.Label("Latitud (°)"), dcc.Input(id='lat_tx', type='number', value=4.7),
        html.Label("Longitud (°)"), dcc.Input(id='lon_tx', type='number', value=-74.1),
        html.Label("Frecuencia de Subida (GHz)"), dcc.Input(id='freq_up', type='number', value=14.0),
        html.Label("EIRP TX (dBW)"), dcc.Input(id='eirp_tx', type='number', value=52),
    ]),

    html.Div([
        html.H4("Satélite y Condiciones"),
        html.Label("Longitud Orbital del Satélite (°)"), dcc.Input(id='lon_sat', type='number', value=-70.0),
        html.Label("G/T del Satélite (dB/K)"), dcc.Input(id='gt_sat', type='number', value=3),
    ]),

    html.Div([
        html.H4("Estación Terrena Receptora"),
        html.Label("Latitud (°)"), dcc.Input(id='lat_rx', type='number', value=10.4),
        html.Label("Longitud (°)"), dcc.Input(id='lon_rx', type='number', value=-75.5),
        html.Label("Frecuencia de Bajada (GHz)"), dcc.Input(id='freq_down', type='number', value=11.0),
        html.Label("EIRP Satélite (dBW)"), dcc.Input(id='eirp_sat', type='number', value=45),
        html.Label("G/T Receptor (dB/K)"), dcc.Input(id='gt_rx', type='number', value=30),
    ]),

    html.Div([
        html.H4("Condiciones Adicionales"),
        html.Label("Desapuntamiento (°)"), dcc.Input(id='theta_offset', type='number', value=0.5),
        html.Label("Ancho 3dB de antena (°)"), dcc.Input(id='theta_3db', type='number', value=2.0),
        html.Label("¿Lluvia en subida?"), dcc.Checklist(id='rain_up', options=[{'label': 'Sí', 'value': 'yes'}]),
        html.Label("¿Lluvia en bajada?"), dcc.Checklist(id='rain_down', options=[{'label': 'Sí', 'value': 'yes'}]),
        html.Label("Atenuación por lluvia (dB)"), dcc.Input(id='atten_rain', type='number', value=2)
    ]),

    html.Button("Calcular", id='calc', n_clicks=0),
    html.Div(id='output')
])

@app.callback(
    Output('output', 'children'),
    Input('calc', 'n_clicks'),
    [Input('lat_tx', 'value'), Input('lon_tx', 'value'), Input('freq_up', 'value'), Input('eirp_tx', 'value'),
     Input('lat_rx', 'value'), Input('lon_rx', 'value'), Input('freq_down', 'value'),
     Input('eirp_sat', 'value'), Input('gt_rx', 'value'), Input('lon_sat', 'value'), Input('gt_sat', 'value'),
     Input('theta_offset', 'value'), Input('theta_3db', 'value'), Input('rain_up', 'value'),
     Input('rain_down', 'value'), Input('atten_rain', 'value')]
)
def update_output(n, lat_tx, lon_tx, freq_up, eirp_tx,
                  lat_rx, lon_rx, freq_down, eirp_sat, gt_rx,
                  lon_sat, gt_sat, theta_offset, theta_3db,
                  rain_up, rain_down, atten_rain):

    az_tx, el_tx, r_tx = calc_az_el_range(lat_tx, lon_tx, lon_sat)
    az_rx, el_rx, r_rx = calc_az_el_range(lat_rx, lon_rx, lon_sat)

    fspl_up = free_space_loss(r_tx, freq_up)
    fspl_down = free_space_loss(r_rx, freq_down)

    CN0_up = C_N0(eirp_tx - rain_attenuation(bool(rain_up), atten_rain), fspl_up, gt_sat)
    CN0_down = C_N0(eirp_sat - rain_attenuation(bool(rain_down), atten_rain), fspl_down, gt_rx)

    CN0_total = total_link_margin(CN0_up, CN0_down)
    pointing_loss_dB = pointing_loss(theta_offset, theta_3db)

    return html.Div([
        html.H4("Resultados del Enlace Satelital"),
        html.P(f"Estación TX: Azimut={az_tx:.2f}°, Elevación={el_tx:.2f}°, Rango={r_tx:.2f} km, FSPL Subida={fspl_up:.2f} dB"),
        html.P(f"Estación RX: Azimut={az_rx:.2f}°, Elevación={el_rx:.2f}°, Rango={r_rx:.2f} km, FSPL Bajada={fspl_down:.2f} dB"),
        html.P(f"C/N0 subida: {CN0_up:.2f} dBHz"),
        html.P(f"C/N0 bajada: {CN0_down:.2f} dBHz"),
        html.P(f"C/N0 total del enlace: {CN0_total:.2f} dBHz"),
        html.P(f"Pérdidas por desapuntamiento: {pointing_loss_dB:.2f} dB"),
        html.P(f"Pérdida por lluvia subida: {rain_attenuation(bool(rain_up), atten_rain):.2f} dB"),
        html.P(f"Pérdida por lluvia bajada: {rain_attenuation(bool(rain_down), atten_rain):.2f} dB")
    ])

if __name__ == '__main__':
    app.run(debug=True)