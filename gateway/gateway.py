from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json

app = Flask(__name__)
CORS(app)

# Configuración de servicios
SERVICES = {
    'auth': 'http://localhost:5001',
    'products': 'http://localhost:5002',
    'cart': 'http://localhost:5003',
    'orders': 'http://localhost:5004'
}

def proxy_request(service_url, path, method='GET', headers=None, data=None):
    """Proxy para reenviar requests a los microservicios"""
    try:
        url = f"{service_url}{path}"
        
        if headers is None:
            headers = {}
        
        # Copiar headers importantes
        if request.headers.get('Authorization'):
            headers['Authorization'] = request.headers.get('Authorization')
        
        if request.headers.get('Content-Type'):
            headers['Content-Type'] = request.headers.get('Content-Type')
        
        if method == 'GET':
            response = requests.get(url, headers=headers, params=request.args)
        elif method == 'POST':
            response = requests.post(url, headers=headers, json=data)
        elif method == 'PUT':
            response = requests.put(url, headers=headers, json=data)
        elif method == 'DELETE':
            response = requests.delete(url, headers=headers)
        else:
            return jsonify({'error': 'Método no soportado'}), 405
        
        return response.json(), response.status_code
        
    except requests.RequestException as e:
        return jsonify({'error': f'Error conectando con el servicio: {str(e)}'}), 503
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check del gateway y todos los servicios"""
    services_status = {}
    
    for service_name, service_url in SERVICES.items():
        try:
            response = requests.get(f"{service_url}/health", timeout=5)
            services_status[service_name] = {
                'status': 'OK' if response.status_code == 200 else 'ERROR',
                'response_time': response.elapsed.total_seconds()
            }
        except requests.RequestException:
            services_status[service_name] = {'status': 'DOWN', 'response_time': None}
    
    all_ok = all(status['status'] == 'OK' for status in services_status.values())
    
    return jsonify({
        'gateway_status': 'OK',
        'services': services_status,
        'all_services_ok': all_ok
    }), 200 if all_ok else 503

# RUTAS DE AUTENTICACIÓN
@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    return proxy_request(SERVICES['auth'], '/login', 'POST', data=data)

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    return proxy_request(SERVICES['auth'], '/register', 'POST', data=data)

@app.route('/api/auth/validate-token', methods=['POST'])
def validate_token():
    return proxy_request(SERVICES['auth'], '/validate-token', 'POST')

# RUTAS DE PRODUCTOS
@app.route('/api/products', methods=['GET', 'POST'])
def products():
    if request.method == 'GET':
        return proxy_request(SERVICES['products'], '/products', 'GET')
    else:  # POST
        data = request.get_json()
        return proxy_request(SERVICES['products'], '/products', 'POST', data=data)

@app.route('/api/products/<int:product_id>', methods=['GET', 'PUT', 'DELETE'])
def product_detail(product_id):
    path = f'/products/{product_id}'
    
    if request.method == 'GET':
        return proxy_request(SERVICES['products'], path, 'GET')
    elif request.method == 'PUT':
        data = request.get_json()
        return proxy_request(SERVICES['products'], path, 'PUT', data=data)
    else:  # DELETE
        return proxy_request(SERVICES['products'], path, 'DELETE')

# RUTAS DE CATEGORÍAS
@app.route('/api/categories', methods=['GET', 'POST'])
def categories():
    if request.method == 'GET':
        return proxy_request(SERVICES['products'], '/categories', 'GET')
    else:  # POST
        data = request.get_json()
        return proxy_request(SERVICES['products'], '/categories', 'POST', data=data)

@app.route('/api/categories/<int:category_id>', methods=['PUT', 'DELETE'])
def category_detail(category_id):
    path = f'/categories/{category_id}'
    
    if request.method == 'PUT':
        data = request.get_json()
        return proxy_request(SERVICES['products'], path, 'PUT', data=data)
    else:  # DELETE
        return proxy_request(SERVICES['products'], path, 'DELETE')

# RUTAS DE CARRITO
@app.route('/api/cart', methods=['GET'])
def get_cart():
    return proxy_request(SERVICES['cart'], '/cart', 'GET')

@app.route('/api/cart/add', methods=['POST'])
def add_to_cart():
    data = request.get_json()
    return proxy_request(SERVICES['cart'], '/cart/add', 'POST', data=data)

@app.route('/api/cart/update/<int:item_id>', methods=['PUT'])
def update_cart_item(item_id):
    data = request.get_json()
    path = f'/cart/update/{item_id}'
    return proxy_request(SERVICES['cart'], path, 'PUT', data=data)

@app.route('/api/cart/remove/<int:item_id>', methods=['DELETE'])
def remove_cart_item(item_id):
    path = f'/cart/remove/{item_id}'
    return proxy_request(SERVICES['cart'], path, 'DELETE')

@app.route('/api/cart/clear', methods=['DELETE'])
def clear_cart():
    return proxy_request(SERVICES['cart'], '/cart/clear', 'DELETE')

# RUTAS DE PEDIDOS
@app.route('/api/orders', methods=['GET', 'POST'])
def orders():
    if request.method == 'GET':
        return proxy_request(SERVICES['orders'], '/orders', 'GET')
    else:  # POST
        return proxy_request(SERVICES['orders'], '/orders', 'POST')

@app.route('/api/orders/<int:order_id>', methods=['GET'])
def order_detail(order_id):
    path = f'/orders/{order_id}'
    return proxy_request(SERVICES['orders'], path, 'GET')

@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
def update_order_status(order_id):
    data = request.get_json()
    path = f'/orders/{order_id}/status'
    return proxy_request(SERVICES['orders'], path, 'PUT', data=data)

@app.route('/api/orders/stats', methods=['GET'])
def order_stats():
    return proxy_request(SERVICES['orders'], '/orders/stats', 'GET')

# Ruta catch-all para errores 404
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint no encontrado'}), 404

# Ruta catch-all para errores 500
@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Error interno del servidor'}), 500

if __name__ == '__main__':
    print("=== API GATEWAY INICIADO ===")
    print("Servicios configurados:")
    for name, url in SERVICES.items():
        print(f"  - {name.upper()}: {url}")
    print("Gateway disponible en: http://localhost:5000")
    print("Health Check: http://localhost:5000/health")
    print("================================")
    
    app.run(debug=True, port=5000, host='0.0.0.0')