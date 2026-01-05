import requests
import json
from urllib.parse import urlparse

def obtener_info_mercado(url_evento):
    # --- 1. EXTRACCIÓN ROBUSTA DEL SLUG ---
    # Usamos urlparse para separar la ruta (path) de los argumentos (?tid=...)
    parsed = urlparse(url_evento)
    path = parsed.path # Ejemplo: /sports/nfl/games/week/13/nfl-bal-pit-2026-01-04
    
    # Limpiamos barras al final si las hubiera y tomamos el último segmento
    slug = path.strip("/").split("/")[-1]

    if not slug:
        print("❌ Error: No se pudo detectar un slug válido en la URL.")
        return

    print(f"🔍 Slug detectado: {slug}")
    print("⏳ Consultando API...")

    # --- 2. PETICIÓN A LA API ---
    api_url = f"https://gamma-api.polymarket.com/events?slug={slug}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    try:
        response = requests.get(api_url, headers=headers)
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        return

    if not data:
        print("❌ La API devolvió una lista vacía. El slug podría ser incorrecto o el evento no existe en Gamma API.")
        return

    # Tomamos el primer evento (normalmente el único coincidente)
    evento = data[0] if isinstance(data, list) else data
    
    # --- 3. CONSTRUCCIÓN DEL JSON ---
    resultado_limpio = {
        "event_title": evento.get("title"),
        "event_id": evento.get("id"),
        "markets": []
    }

    for market in evento.get("markets", []):
        # Lógica para encontrar el nombre: groupItemTitle > question > 'Mercado'
        sub_titulo = market.get("groupItemTitle")
        if not sub_titulo:
            sub_titulo = market.get("question")
        
        mercado_info = {
            "sub_market_name": sub_titulo,
            "slug": market.get("slug"),
            "conditionId": market.get("conditionId"),
            "questionId": market.get("questionID"),
            "status": "Active" if market.get("active") else "Closed/Resolved",
            "outcomes": market.get("outcomes") # Muestra [Yes, No] o nombres de equipos
        }
        resultado_limpio["markets"].append(mercado_info)

    # --- 4. SALIDA ---
    json_output = json.dumps(resultado_limpio, indent=4)
    print("\n✅ Datos extraídos:\n")
    print(json_output)

# --- EJECUCIÓN ---
if __name__ == "__main__":
    # Prueba con tu URL de NFL
    url = input("Introduce la URL (Política o Deportes): ")
    obtener_info_mercado(url)