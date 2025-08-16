#!/usr/bin/env python3
"""
Script para iniciar todos los microservicios del e-commerce
"""
import subprocess
import sys
import time
import os
import threading

# Lista de servicios y sus puertos
SERVICES = [
    {"name": "API Gateway", "file": "gateway/gateway.py", "port": 5000},
    {"name": "Auth Service", "file": "auth_service/auth_service.py", "port": 5001},
    {"name": "Product Service", "file": "product_service/product_service.py", "port": 5002},
    {"name": "Cart Service", "file": "cart_service/cart_service.py", "port": 5003},
    {"name": "Order Service", "file": "order_service/order_service.py", "port": 5004}
]

def run_service(service):
    """Ejecuta un servicio en un proceso separado"""
    try:
        print(f"🚀 Iniciando {service['name']} en puerto {service['port']}...")
        process = subprocess.run([
            sys.executable, service['file']
        ], cwd=os.path.dirname(os.path.abspath(__file__)))
    except KeyboardInterrupt:
        print(f"\n❌ {service['name']} detenido por el usuario")
    except Exception as e:
        print(f"\n❌ Error en {service['name']}: {e}")

def check_dependencies():
    """Verifica que las dependencias estén instaladas"""
    print("🔍 Verificando dependencias...")
    
    try:
        import flask
        import mysql.connector
        import bcrypt
        import jwt
        import requests
        print("✅ Todas las dependencias están instaladas")
        return True
    except ImportError as e:
        print(f"❌ Falta instalar dependencias: {e}")
        print("\n📋 Para instalar las dependencias, ejecuta:")
        print("pip install flask flask-cors mysql-connector-python bcrypt PyJWT requests")
        return False

def main():
    print("="*60)
    print("🏪 E-COMMERCE MICROSERVICES STARTUP SCRIPT")
    print("="*60)
    
    # Verificar dependencias
    if not check_dependencies():
        sys.exit(1)
    
    print("\n📋 Servicios a iniciar:")
    for service in SERVICES:
        print(f"  • {service['name']} - Puerto {service['port']}")
    
    print("\n⚠️  INSTRUCCIONES IMPORTANTES:")
    print("1. Asegúrate de que XAMPP esté ejecutándose (Apache y MySQL)")
    print("2. Que la base de datos 'ecommerce_db' esté creada")
    print("3. Que hayas ejecutado el script SQL para crear las tablas")
    print("4. Cada servicio se ejecutará en una terminal separada")
    print("5. Para detener los servicios, presiona Ctrl+C en cada terminal")
    
    input("\n🔄 Presiona ENTER para continuar o Ctrl+C para cancelar...")
    
    print("\n🚀 Iniciando servicios...")
    print("💡 Cada servicio se abrirá en una ventana de terminal separada")
    
    # Iniciar cada servicio en un proceso separado
    for i, service in enumerate(SERVICES):
        print(f"\n({i+1}/{len(SERVICES)}) Iniciando {service['name']}...")
        
        # Crear comando para abrir nueva terminal
        if os.name == 'nt':  # Windows
            cmd = f'start cmd /k "python {service["file"]}"'
            os.system(cmd)
        else:  # Linux/Mac
            cmd = f'gnome-terminal -- python3 {service["file"]}'
            os.system(cmd)
        
        time.sleep(2)  # Esperar un poco entre servicios
    
    print("\n" + "="*60)
    print("✅ SERVICIOS INICIADOS EXITOSAMENTE!")
    print("="*60)
    print("\n📡 URLs de acceso:")
    print(f"  • API Gateway: http://localhost:5000")
    print(f"  • Frontend Web: http://localhost:5000 (abrir index.html)")
    print(f"  • Health Check: http://localhost:5000/health")
    print("\n🔐 Credenciales por defecto:")
    print("  • Usuario: admin")
    print("  • Contraseña: 123456")
    
    print("\n📊 Para monitorear los servicios:")
    for service in SERVICES:
        print(f"  • {service['name']}: http://localhost:{service['port']}/health")
    
    print("\n⚠️  Para detener todos los servicios:")
    print("  • Ve a cada terminal y presiona Ctrl+C")
    print("  • O cierra las ventanas de terminal")
    
    print("\n🎉 ¡El sistema está listo para usar!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Proceso cancelado por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)