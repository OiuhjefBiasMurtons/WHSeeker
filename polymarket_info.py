import requests
import json
import sys

def obtener_info_mercado(url_evento):
    # 1. Limpieza de URL para obtener el slug principal del evento
    try:
        if "polymarket.com/event/" in url_evento:
            event_slug = url_evento.split("polymarket.com/event/")[1].split("?")[0]
        else:
            event_slug = url_evento
    except IndexError:
        print("❌ Error: La URL no tiene el formato esperado.")
        return

    print(f"🔍 Buscando información para: {event_slug}...")

    # 2. Petición a la API
    api_url = f"https://gamma-api.polymarket.com/events?slug={event_slug}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    try:
        response = requests.get(api_url, headers=headers)
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        print(f"❌ Error al conectar con la API: {e}")
        return

    if not data:
        print("❌ No se encontraron datos. Verifica la URL.")
        return

    # Tomamos el primer evento devuelto (generalmente es único si buscamos por slug)
    evento = data[0] if isinstance(data, list) else data
    
    # 3. Construcción del JSON
    resultado_limpio = {
        "event_title": evento.get("title"),
        "event_id": evento.get("id"),
        "markets": []
    }

    for market in evento.get("markets", []):
        # Determinar nombre legible del sub-mercado
        sub_titulo = market.get("groupItemTitle")
        if not sub_titulo:
            sub_titulo = market.get("question", "Mercado Principal")

        mercado_info = {
            "sub_market_name": sub_titulo,
            "slug": market.get("slug"),  # <--- AQUI ESTÁ EL CAMPO NUEVO
            "conditionId": market.get("conditionId"),
            "questionId": market.get("questionID"),
            "status": "Active" if market.get("active") else "Closed/Resolved",
            "outcomes": market.get("outcomes")
        }
        resultado_limpio["markets"].append(mercado_info)

    # 4. Salida en consola
    json_output = json.dumps(resultado_limpio, indent=4)
    print("\n✅ Datos extraídos con éxito:\n")
    print(json_output)

# --- EJECUCIÓN ---
if __name__ == "__main__":
    url_usuario = input("Introduce la URL del evento de Polymarket: ")
    obtener_info_mercado(url_usuario)