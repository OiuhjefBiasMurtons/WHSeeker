#!/usr/bin/env python3
"""
Polymarket Whale Detector - Paso a Paso
Empezando desde cero para entender cómo funciona la API
"""

import requests
import json
from dotenv import load_dotenv
import os

# Cargar credenciales
load_dotenv()

# URLs de API
GAMMA_API = "https://gamma-api.polymarket.com"
DATA_API = "https://data-api.polymarket.com"
CLOB_API = "https://clob.polymarket.com"

def paso_1_obtener_info_mercado():
    """
    PASO 1: Obtener información básica del mercado de Venezuela
    URL: https://polymarket.com/event/will-the-us-invade-venezuela-in-2025
    """
    print("="*70)
    print("PASO 1: Obtener información del mercado")
    print("="*70)
    
    # El slug es la parte final de la URL
    slug = "will-the-us-invade-venezuela-in-2025"
    
    print(f"\n🔍 Buscando mercado con slug: {slug}")
    
    try:
        # Intentar obtener por slug
        url = f"{GAMMA_API}/markets"
        params = {"slug": slug}
        
        print(f"📡 GET {url}")
        print(f"   Params: {params}")
        
        response = requests.get(url, params=params, timeout=10)
        
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            # Guardar respuesta completa para inspección
            with open('market_response.json', 'w') as f:
                json.dump(data, f, indent=2)
            
            print(f"✅ Respuesta guardada en: market_response.json")
            
            # Mostrar información clave
            if isinstance(data, list) and len(data) > 0:
                market = data[0]
            elif isinstance(data, dict):
                market = data
            else:
                print("❌ Formato de respuesta inesperado")
                return None
            
            print(f"\n📊 INFORMACIÓN DEL MERCADO INDIVIDUAL:")
            print(f"   Pregunta: {market.get('question', 'N/A')}")
            print(f"   Condition ID: {market.get('conditionId', 'N/A')}")
            print(f"   Slug: {market.get('slug', 'N/A')}")
            print(f"   Volumen Total: ${market.get('volumeNum', 0):,.2f}")
            print(f"   Activo: {market.get('active', 'N/A')}")
            print(f"   Cerrado: {market.get('closed', 'N/A')}")
            
            # Mostrar información del evento (que puede tener múltiples mercados)
            events = market.get('events', [])
            if events and len(events) > 0:
                event = events[0]
                print(f"\n� INFORMACIÓN DEL EVENTO (ACTIVO):")
                print(f"   Título: {event.get('title', 'N/A')}")
                print(f"   Volumen 24h: ${event.get('volume24hr', 0):,.2f}")
                print(f"   Volumen Total: ${event.get('volume', 0):,.2f}")
                print(f"   Activo: {event.get('active', 'N/A')}")
                print(f"   Cerrado: {event.get('closed', 'N/A')}")
                print(f"   Liquidez: ${event.get('liquidity', 0):,.2f}")
            
            # Mostrar clobTokenIds si existen
            clob_token_ids = market.get('clobTokenIds')
            if clob_token_ids:
                print(f"\n🔑 CLOB Token IDs:")
                if isinstance(clob_token_ids, str):
                    clob_ids = json.loads(clob_token_ids)
                else:
                    clob_ids = clob_token_ids
                for i, token_id in enumerate(clob_ids):
                    print(f"   {i+1}. {token_id}")
            
            return market
            
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"   Respuesta: {response.text[:200]}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def main():
    """Función principal"""
    print("\n🐋 POLYMARKET WHALE DETECTOR - PASO A PASO")
    print("="*70)
    print()
    
    # PASO 1: Obtener información del mercado
    market = paso_1_obtener_info_mercado()
    
    if market:
        print("\n" + "="*70)
        print("✅ PASO 1 COMPLETADO")
        print("="*70)
        print("\nPróximos pasos:")
        print("  2. Obtener trades del mercado")
        print("  3. Filtrar trades grandes (ballenas)")
        print("  4. Monitorear en tiempo real")
    else:
        print("\n" + "="*70)
        print("❌ PASO 1 FALLÓ")
        print("="*70)


if __name__ == "__main__":
    main()
