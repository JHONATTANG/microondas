'''import folium

# Coordenadas de las ciudades
cities = [
    {"name": "Bogotá", "coords": (4.711, -74.072), "color": "blue"},
    {"name": "Medellín", "coords": (6.244, -75.581), "color": "green"},
]

# Crear un mapa centrado entre las dos ciudades
map_center = [5.5, -74.8]
city_map = folium.Map(location=map_center, zoom_start=7)

# Añadir marcadores
for city in cities:
    folium.Marker(
        location=city["coords"],
        popup=city["name"],
        icon=folium.Icon(color=city["color"])
    ).add_to(city_map)

# Coordenadas en grados
lat1 = 4.439167
lon1 = -74.019442
lat2 = 3.567778
lon2 = -73.717219
f = 7.442 Ghz

# Guardar y mostrar el mapa
city_map.save("colombia_cities.html")
print("Mapa guardado como 'colombia_cities.html'")
'''
import tkinter as tk
from tkinter import ttk, messagebox
import folium
import math
import webbrowser
import matplotlib.pyplot as plt
import numpy as np

# Constante para el radio de la Tierra en kilómetros
RADIO_TIERRA = 6371


def calcular_distancia_haversine(lat1, lon1, lat2, lon2):
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    delta_lat = lat2_rad - lat1_rad
    delta_lon = lon1_rad - lon2_rad
    a = math.sin(delta_lat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    distancia = RADIO_TIERRA * c
    return distancia


def crear_mapa(lat1, lon1, lat2, lon2, ciudad1, ciudad2):
    center_lat = (lat1 + lat2) / 2
    center_lon = (lon1 + lon2) / 2
    mapa = folium.Map(location=[center_lat, center_lon], zoom_start=7)
    folium.Marker([lat1, lon1], popup=ciudad1, icon=folium.Icon(color='blue')).add_to(mapa)
    folium.Marker([lat2, lon2], popup=ciudad2, icon=folium.Icon(color='green')).add_to(mapa)
    folium.PolyLine([(lat1, lon1), (lat2, lon2)], color='red', weight=2.5, opacity=0.8).add_to(mapa)
    mapa.save("mapa_enlace.html")
    webbrowser.open("mapa_enlace.html")


def calcular_radio_primera_zona_fresnel(distancia_total_km, frecuencia_ghz):
    distancia_total_m = distancia_total_km * 1000
    longitud_onda = 300 / frecuencia_ghz  # Longitud de onda en metros
    radio_maximo = 0.5 * math.sqrt(longitud_onda * distancia_total_m)
    return radio_maximo


def calcular_altura_minima_fresnel(distancia_km, frecuencia_ghz):
    radio_fresnel = calcular_radio_primera_zona_fresnel(distancia_km, frecuencia_ghz)
    altura_minima = 0.6 * radio_fresnel  # Factor de 60% para despejar la zona de Fresnel
    return altura_minima

def mostrar_perfil_terreno(frame_resultados):
    from PIL import Image, ImageTk
    img = Image.open("C:/Users/Windows/Downloads/Perfil terreno.jfif")
    img = img.resize((600, 400))
    img_tk = ImageTk.PhotoImage(img)
    label_img = tk.Label(frame_resultados, image=img_tk)
    label_img.image = img_tk
    label_img.pack(anchor="w", pady=10)


def generar_grafica_perfil(distancia_km, altura_minima):
    x = np.linspace(0, distancia_km, 100)
    perfil = np.linspace(altura_minima, altura_minima, 100)
    plt.figure(figsize=(10, 6))
    plt.plot(x, perfil, label="Altura Mínima Fresnel", color="green")
    plt.title("Perfil del Terreno y Zona de Fresnel")
    plt.xlabel("Distancia (km)")
    plt.ylabel("Altura Mínima (m)")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.show()


def calcular():
    try:
        lat1 = float(entry_lat1.get())
        lon1 = float(entry_lon1.get())
        lat2 = float(entry_lat2.get())
        lon2 = float(entry_lon2.get())
        ciudad1 = entry_ciudad1.get()
        ciudad2 = entry_ciudad2.get()
        frecuencia = float(entry_frecuencia.get())

        distancia = calcular_distancia_haversine(lat1, lon1, lat2, lon2)
        radio_fresnel = calcular_radio_primera_zona_fresnel(distancia, frecuencia)
        altura_minima = calcular_altura_minima_fresnel(distancia, frecuencia)
        label_distancia_val.config(text=f"Distancia: {distancia:.2f} km")
        label_fresnel_val.config(text=f"Radio Fresnel: {radio_fresnel:.2f} m")
        label_altura_val.config(text=f"Altura Mínima Para antena: {altura_minima:.2f} m")

        crear_mapa(lat1, lon1, lat2, lon2, ciudad1, ciudad2)
        mostrar_perfil_terreno(frame_resultados)


    except ValueError:
        messagebox.showerror("Error", "Por favor, ingrese valores numéricos válidos.")


# Configuración de la ventana principal
ventana = tk.Tk()
ventana.title("Mapa y Análisis de Enlace de Microondas")

frame_entrada = ttk.LabelFrame(ventana, text="Datos del Enlace")
frame_entrada.pack(padx=10, pady=10, fill="x")

# Entradas para Ciudad 1
ttk.Label(frame_entrada, text="Ciudad 1:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
entry_ciudad1 = ttk.Entry(frame_entrada, width=20)
entry_ciudad1.grid(row=0, column=1, padx=5, pady=5)
ttk.Label(frame_entrada, text="Latitud Ciudad 1:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
entry_lat1 = ttk.Entry(frame_entrada, width=15)
entry_lat1.grid(row=1, column=1, padx=5, pady=5)
ttk.Label(frame_entrada, text="Longitud Ciudad 1:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
entry_lon1 = ttk.Entry(frame_entrada, width=15)
entry_lon1.grid(row=2, column=1, padx=5, pady=5)

# Entradas para Ciudad 2
ttk.Label(frame_entrada, text="Ciudad 2:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
entry_ciudad2 = ttk.Entry(frame_entrada, width=20)
entry_ciudad2.grid(row=0, column=3, padx=5, pady=5)
ttk.Label(frame_entrada, text="Latitud Ciudad 2:").grid(row=1, column=2, padx=5, pady=5, sticky="w")
entry_lat2 = ttk.Entry(frame_entrada, width=15)
entry_lat2.grid(row=1, column=3, padx=5, pady=5)
ttk.Label(frame_entrada, text="Longitud Ciudad 2:").grid(row=2, column=2, padx=5, pady=5, sticky="w")
entry_lon2 = ttk.Entry(frame_entrada, width=15)
entry_lon2.grid(row=2, column=3, padx=5, pady=5)

ttk.Label(frame_entrada, text="Frecuencia (GHz):").grid(row=3, column=0, padx=5, pady=5, sticky="w")
entry_frecuencia = ttk.Entry(frame_entrada, width=15)
entry_frecuencia.grid(row=3, column=1, padx=5, pady=5)

boton_calcular = ttk.Button(ventana, text="Generar Mapa y Perfil", command=calcular)
boton_calcular.pack(pady=10)

frame_resultados = ttk.LabelFrame(ventana, text="Resultados del Cálculo")
frame_resultados.pack(padx=10, pady=10, fill="x")

label_distancia_val = ttk.Label(frame_resultados, text="")
label_distancia_val.pack(anchor="w")
label_fresnel_val = ttk.Label(frame_resultados, text="")
label_fresnel_val.pack(anchor="w")
label_altura_val = ttk.Label(frame_resultados, text="")
label_altura_val.pack(anchor="w")

ventana.mainloop()
