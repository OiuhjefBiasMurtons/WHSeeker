#!/usr/bin/env python3
"""
Polymarket Trades Analyzer
Obtiene y analiza los trades más grandes de un mercado
"""

import requests
import json
from datetime import datetime
from dotenv import load_dotenv
import os
import argparse
from pathlib import Path
import io
import sys

# Cargar credenciales
load_dotenv()

# URLs de API
GAMMA_API = "https://gamma-api.polymarket.com"
DATA_API = "https://data-api.polymarket.com"
CLOB_API = "https://clob.polymarket.com"

def obtener_info_mercado(slug):
    """
    Obtiene información básica del mercado
    """
    try:
        url = f"{GAMMA_API}/markets"
        params = {"slug": slug}
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list) and len(data) > 0:
                return data[0]
            elif isinstance(data, dict):
                return data
        return None
    except Exception as e:
        print(f"❌ Error al obtener mercado: {e}")
        return None


def obtener_trades(condition_id, slug, limit=100):
    """
    Obtiene trades del mercado usando el condition_id
    
    Args:
        condition_id: ID de la condición del mercado
        slug: Slug del mercado (para nombrar el archivo)
        limit: Número máximo de trades a obtener
    
    Returns:
        Tupla (trades, filepath) o (None, None) si hay error
    """
    print(f"\n🔍 Obteniendo trades del mercado...")
    print(f"   Condition ID: {condition_id[:20]}...")
    print(f"   Límite: {limit} trades")
    
    try:
        # Intentar con Data API
        url = f"{DATA_API}/trades"
        params = {
            "market": condition_id,
            "limit": limit
        }
        
        print(f"\n📡 GET {url}")
        print(f"   Params: market={condition_id[:20]}..., limit={limit}")
        
        response = requests.get(url, params=params, timeout=10)
        
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            trades = response.json()
            
            # Crear carpeta trades si no existe
            trades_dir = Path("trades")
            trades_dir.mkdir(exist_ok=True)
            
            # Generar nombre de archivo con slug y timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{slug}_{timestamp}.json"
            filepath = trades_dir / filename
            
            # Guardar respuesta
            with open(filepath, 'w') as f:
                json.dump(trades, f, indent=2)
            
            print(f"✅ Respuesta guardada en: {filepath}")
            print(f"📈 Total de trades obtenidos: {len(trades)}")
            
            return trades, str(filepath)
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"   Respuesta: {response.text[:300]}")
            return None, None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None, None


def calcular_valor_trade(trade):
    """
    Calcula el valor en USD de un trade
    
    En Polymarket:
    - size: tamaño en USDC (ya está en USD)
    - price: precio del outcome (0-1)
    
    Returns:
        Valor en USD
    """
    try:
        size = float(trade.get('size', 0))
        # El size ya está en USD (USDC)
        return size
    except (ValueError, TypeError):
        return 0.0


def analizar_trades(trades):
    """
    Analiza los trades y encuentra los más grandes
    
    Args:
        trades: Lista de trades
    
    Returns:
        Lista de trades ordenados por tamaño (de mayor a menor)
    """
    if not trades:
        return []
    
    # Agregar valor calculado a cada trade
    for trade in trades:
        trade['valor_usd'] = calcular_valor_trade(trade)
    
    # Ordenar por valor (de mayor a menor)
    trades_ordenados = sorted(trades, key=lambda x: x['valor_usd'], reverse=True)
    
    return trades_ordenados


def mostrar_top_trades(trades, top=20):
    """
    Muestra los top N trades más grandes y retorna el texto formateado
    """
    output = []
    output.append(f"\n{'='*80}")
    output.append(f"🐋 TOP {top} TRADES MÁS GRANDES")
    output.append(f"{'='*80}\n")
    
    for i, trade in enumerate(trades[:top], 1):
        valor = trade['valor_usd']
        side = trade.get('side', 'N/A').upper()
        price = float(trade.get('price', 0))
        outcome = trade.get('outcome', 'N/A')
        
        # Timestamp
        ts = trade.get('timestamp', trade.get('createdAt', 'N/A'))
        if isinstance(ts, str):
            try:
                dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
                timestamp_str = dt.strftime('%Y-%m-%d %H:%M:%S')
            except:
                timestamp_str = ts
        else:
            try:
                dt = datetime.fromtimestamp(float(ts))
                timestamp_str = dt.strftime('%Y-%m-%d %H:%M:%S')
            except:
                timestamp_str = str(ts)
        
        # Emoji según el tamaño
        if valor >= 10000:
            emoji = "🐋"  # Ballena grande
        elif valor >= 5000:
            emoji = "🦈"  # Tiburón
        elif valor >= 1000:
            emoji = "🐟"  # Pez grande
        else:
            emoji = "🐠"  # Pez normal
        
        # Información del usuario
        wallet = trade.get('proxyWallet', 'N/A')
        username = trade.get('name', '')
        pseudonym = trade.get('pseudonym', '')
        tx_hash = trade.get('transactionHash', 'N/A')
        
        # Determinar el nombre a mostrar
        if username and username != '':
            display_name = username
        elif pseudonym and pseudonym != '':
            display_name = pseudonym
        else:
            display_name = 'Anónimo'
        
        # URL del perfil en Polymarket
        profile_url = f"https://polymarket.com/profile/{wallet}" if wallet != 'N/A' else 'N/A'
        
        output.append(f"{emoji} #{i:2d} | ${valor:12,.2f} USD")
        output.append(f"       Lado: {side:4s} | Precio: {price:.4f} ({price*100:.2f}%)")
        output.append(f"       Outcome: {outcome}")
        output.append(f"       Fecha: {timestamp_str}")
        output.append(f"       Usuario: {display_name}")
        output.append(f"       Wallet: {wallet}")
        output.append(f"       Perfil: {profile_url}")
        if tx_hash != 'N/A':
            output.append(f"       TX: {tx_hash[:20]}...{tx_hash[-10:]}")
        output.append("")
    
    text = "\n".join(output)
    print(text)
    return text


def generar_estadisticas(trades):
    """
    Genera estadísticas sobre los trades y retorna el texto formateado
    """
    if not trades:
        return ""
    
    valores = [t['valor_usd'] for t in trades]
    total_volumen = sum(valores)
    promedio = total_volumen / len(valores) if valores else 0
    maximo = max(valores) if valores else 0
    minimo = min(valores) if valores else 0
    
    # Contar por lado
    buys = sum(1 for t in trades if t.get('side', '').upper() == 'BUY')
    sells = sum(1 for t in trades if t.get('side', '').upper() == 'SELL')
    
    output = []
    output.append(f"\n{'='*80}")
    output.append(f"📊 ESTADÍSTICAS")
    output.append(f"{'='*80}\n")
    output.append(f"Total de trades analizados: {len(trades)}")
    output.append(f"Volumen total: ${total_volumen:,.2f}")
    output.append(f"Promedio por trade: ${promedio:,.2f}")
    output.append(f"Trade más grande: ${maximo:,.2f}")
    output.append(f"Trade más pequeño: ${minimo:,.2f}")
    output.append(f"\nDistribución:")
    output.append(f"  COMPRAS (BUY):  {buys:4d} ({buys/len(trades)*100:.1f}%)")
    output.append(f"  VENTAS (SELL):  {sells:4d} ({sells/len(trades)*100:.1f}%)")
    
    text = "\n".join(output)
    print(text)
    return text


def main():
    """Función principal"""
    # Configurar parser de argumentos
    parser = argparse.ArgumentParser(
        description='Polymarket Trades Analyzer - Analiza los trades más grandes de un mercado'
    )
    parser.add_argument(
        '--slug',
        type=str,
        default='will-the-us-invade-venezuela-by-january-31-2026',
        help='Slug del mercado a analizar (ej: will-the-us-invade-venezuela-by-january-31-2026)'
    )
    parser.add_argument(
        '--limit',
        type=int,
        default=100,
        help='Número máximo de trades a obtener (default: 100)'
    )
    parser.add_argument(
        '--top',
        type=int,
        default=20,
        help='Número de top trades a mostrar (default: 20)'
    )
    
    args = parser.parse_args()
    
    print("\n🐋 POLYMARKET TRADES ANALYZER")
    print("="*80)
    
    # Mercado a analizar
    slug = args.slug
    
    print(f"\n📊 Analizando mercado: {slug}")
    
    # Paso 1: Obtener info del mercado
    print("\n" + "="*80)
    print("PASO 1: Obtener información del mercado")
    print("="*80)
    
    market = obtener_info_mercado(slug)
    
    if not market:
        print("❌ No se pudo obtener información del mercado")
        return
    
    condition_id = market.get('conditionId')
    if not condition_id:
        print("❌ No se encontró condition_id")
        return
    
    print(f"✅ Mercado encontrado: {market.get('question', 'N/A')}")
    print(f"   Condition ID: {condition_id}")
    
    # Paso 2: Obtener trades
    print("\n" + "="*80)
    print("PASO 2: Obtener trades del mercado")
    print("="*80)
    
    trades, filepath = obtener_trades(condition_id, slug, limit=args.limit)
    
    if not trades:
        print("❌ No se pudieron obtener trades")
        return
    
    print(f"✅ {len(trades)} trades obtenidos")
    
    # Paso 3: Analizar y ordenar
    print("\n" + "="*80)
    print("PASO 3: Analizar y ordenar trades")
    print("="*80)
    
    trades_ordenados = analizar_trades(trades)
    print(f"✅ Trades analizados y ordenados por tamaño")
    
    # Paso 4: Mostrar resultados y capturar salida
    output_lines = []
    output_lines.append("\n🐋 POLYMARKET TRADES ANALYZER")
    output_lines.append("="*80)
    output_lines.append(f"\n📊 Mercado: {slug}")
    output_lines.append(f"✅ Pregunta: {market.get('question', 'N/A')}")
    output_lines.append(f"   Condition ID: {condition_id}")
    output_lines.append(f"   Total de trades obtenidos: {len(trades)}")
    output_lines.append(f"   Fecha de análisis: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    top_trades_text = mostrar_top_trades(trades_ordenados, top=args.top)
    output_lines.append(top_trades_text)
    
    # Paso 5: Estadísticas
    stats_text = generar_estadisticas(trades_ordenados)
    output_lines.append(stats_text)
    
    # Guardar salida formateada en archivo .txt
    txt_filepath = filepath.replace('.json', '.txt')
    with open(txt_filepath, 'w', encoding='utf-8') as f:
        f.write("\n".join(output_lines))
    
    print("\n" + "="*80)
    print("✅ ANÁLISIS COMPLETADO")
    print("="*80)
    print("\n💡 Archivos generados:")
    print(f"   - {filepath} (datos JSON)")
    print(f"   - {txt_filepath} (reporte formateado)")


if __name__ == "__main__":
    main()
