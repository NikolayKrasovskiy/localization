# -*- coding: utf-8 -*-
import pandas as pd
import requests
from api_keys import YANDEX_GEOCODER_API_KEY, YANDEX_ROUTING_API_KEY

def get_coordinates(address):
    base_url = "https://geocode-maps.yandex.ru/1.x/"
    params = {
        'apikey': YANDEX_GEOCODER_API_KEY,
        'geocode': address,
        'format': 'json'
    }

    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        json_response = response.json()

        # Проверка наличия данных в ответе
        geo_objects = json_response.get('response', {}).get('GeoObjectCollection', {}).get('featureMember', [])
        if geo_objects:
            coordinates = geo_objects[0]['GeoObject']['Point']['pos']
            lon, lat = map(float, coordinates.split())
            return (lat, lon)
        else:
            print(f"No geo objects found for address {address}")
            return None
    except Exception as e:
        print(f"Error geocoding address {address}: {e}")
        return None

def get_road_distance(start_coords, end_coords):
    if not start_coords or not end_coords:
        return None

    base_url = "https://api.routing.yandex.net/v2/route"
    params = {
        'apikey': YANDEX_ROUTING_API_KEY,
        'waypoints': f"{start_coords[1]},{start_coords[0]}|{end_coords[1]},{end_coords[0]}",
        'mode': 'driving',
        'format': 'json'
    }

    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        json_response = response.json()

        # Извлечение расстояния из ответа
        distance = json_response['routes'][0]['sections'][0]['length'] / 1000  # расстояние в километрах
        return distance
    except Exception as e:
        print(f"Error calculating road distance: {e}")
        return None

def main(input_file, output_file):
    try:
        df = pd.read_excel(input_file, engine='openpyxl')
    except FileNotFoundError:
        print(f"File not found: {input_file}")
        return

    # Геокодирование адресов
    df['RC_Coordinates'] = df['RC_City'].apply(get_coordinates)
    df['Address_Coordinates'] = df['Address'].apply(get_coordinates)

    # Расчет расстояний по дорогам
    df['Road_Distance (km)'] = df.apply(
        lambda row: get_road_distance(row['RC_Coordinates'], row['Address_Coordinates']),
        axis=1
    )

    # Сохранение результатов в новый Excel файл
    df.to_excel(output_file, index=False, engine='openpyxl')

# Укажите путь к файлам
input_file_path = 'input_with_coords.xlsx'
output_file_path = 'output_with_road_distance.xlsx'

# Пример использования
main(input_file_path, output_file_path)
