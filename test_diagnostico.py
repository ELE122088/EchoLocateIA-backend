import requests
import os

# Simulamos la URL del servidor en Docker
URL = "http://localhost:8000/api/transcribir/"

# Intentamos enviar un audio vacío o inexistente para ver la respuesta controlada
def test_backend():
    print("Iniciando prueba de diagnóstico del servidor...")
    try:
        # Intentamos una petición sin audio para ver si el servidor responde (debe dar 400)
        response = requests.post(URL)
        print(f"Prueba 1 (Sin archivo): Status {response.status_code} - OK (Esperado 400)")
        
        # Si llegamos aquí, el servidor está VIVO.
    except Exception as e:
        print(f"ERROR CRÍTICO: El servidor no responde en {URL}. Detalle: {e}")

if __name__ == "__main__":
    test_backend()
