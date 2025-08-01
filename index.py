from fast_flights import FlightData, Passengers, Result, get_flights
from datetime import date, timedelta
import subprocess
import time
import random
# --- Configuración de Vuelos ---
FROM_AIRPORT = "MDE"  # Origen
TO_AIRPORT = "BOG"    # Destino
TRIP_TYPE = "one-way" # "one-way" o "round-trip"
SEAT_CLASS = "economy" # "economy", "premium-economy", "business", or "first"
ADULTS = 1
CHILDREN = 0
INFANTS_IN_SEAT = 0
INFANTS_ON_LAP = 0

# --- Rango de Fechas ---
START_DATE = date.today()
END_DATE = START_DATE + timedelta(days=60) # Monitorear hasta dos meses a partir de hoy

# --- Filtros de Precio ---
MAX_PRICE = 300000 # Precio máximo en la moneda del vuelo (ej. COP)
MIN_STOPS = 0      # Número mínimo de escalas (0 para vuelo directo)
MAX_STOPS = 1      # Número máximo de escalas

def get_cheapest_flight(start_date, end_date):
    """
    Busca el vuelo más barato en un rango de fechas dado y guarda los 10 más baratos en un archivo temporal.
    """
    found_flights = []
    current_date = start_date
    while current_date <= end_date:
        print(f"Buscando vuelos para la fecha: {current_date}")
        try:
            flight_data_list = [
                FlightData(date=current_date.strftime("%Y-%m-%d"), from_airport=FROM_AIRPORT, to_airport=TO_AIRPORT)
            ]
            result: Result = get_flights(
                flight_data=flight_data_list,
                trip=TRIP_TYPE,
                seat=SEAT_CLASS,
                passengers=Passengers(adults=ADULTS, children=CHILDREN, infants_in_seat=INFANTS_IN_SEAT, infants_on_lap=INFANTS_ON_LAP),
                fetch_mode="fallback",
            )

            if result and result.flights:
                for flight in result.flights:
                    current_flight_price = None
                    try:
                        precio = flight.price.split()
                        current_flight_price = float(precio[1])
                    except (ValueError, TypeError):
                        print(f"Advertencia: Precio no válido para el vuelo {flight.name} en {current_date}: '{flight.price}'. Se ignorará este vuelo para la comparación de precios.")
                        continue
                    if (current_flight_price <= MAX_PRICE and flight.is_best == True):
                        message = (
                            f"✈️ *Aerolínea:* {flight.name}\n"
                            f"🗓️ *Fecha:* {current_date.strftime("%Y-%m-%d")}\n"
                            f"🛫 *Salida:*  {flight.departure}\n"
                            f"🛬 *Llegada:*  {flight.arrival}\n"
                            f"⏱️ *Duración:*  {flight.duration}\n"
                            f"🛑 *Escalas:*  {flight.stops}\n"
                            f"💰 *Precio:*  {current_flight_price:,.0f} COP\n\n"
                         
                        )
                        found_flights.append({
                            "price": current_flight_price,
                            "message": message
                        })
                        print(message) # Still print as it finds them
            else:
                print(f"No se encontraron vuelos para el {current_date}")

        except Exception as e:
            print(f"Error al buscar vuelos para el {current_date}: {e}")

        current_date += timedelta(days=1)
    
    found_flights.sort(key=lambda x: x["price"])
    top_10_flights = found_flights[:10]
    if top_10_flights:
        temp_file_path = "vuelos.txt"
        with open(temp_file_path, "w", encoding="utf-8") as f:
            f.write(f"*Vuelos Encontrados {FROM_AIRPORT} - {TO_AIRPORT}*\n\n")
            for i, flight_data in enumerate(top_10_flights):
                f.write(f"*Vuelo* #{i+1}:\n")
                f.write(flight_data["message"])
                f.write("\n\n")
        print(f"\nSe han guardado los 10 vuelos más baratos en '{temp_file_path}'")
        return True 
    else:
        return False 
if __name__ == "__main__":
    while True:
        flights_found_and_saved = get_cheapest_flight(START_DATE, END_DATE)
        if flights_found_and_saved:
            print("Vuelo encontrado y guardado, enviando mensaje por WhatsApp...")
            try:
                subprocess.Popen(["node", "sendwpp.js"])
            except Exception as e:
                print(f"Error ejecutando script de WhatsApp: {e}")
        else:
            print("No se encontraron vuelos que cumplan con los criterios en esta pasada para guardar.")
        WAIT_TIME_SECONDS = round(random.uniform(1, 4), 2) * 60 * 60  # entre 1 y 4 horas
        print(f"Esperando {WAIT_TIME_SECONDS / 3600} horas para la próxima búsqueda...")
        time.sleep(WAIT_TIME_SECONDS)
