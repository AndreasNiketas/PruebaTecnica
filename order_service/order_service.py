from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import requests
from functools import wraps

app = Flask(__name__)
CORS(app)

# Configuración de base de datos
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'ecommerce_db'
}

AUTH_SERVICE_URL = 'http://localhost:5001'

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'message': 'Token faltante'}), 401
        
        try:
            response = requests.post(f'{AUTH_SERVICE_URL}/validate-token', 
                                   headers={'Authorization': token})
            
            if response.status_code != 200:
                return jsonify({'message': 'Token inválido'}), 401
                
            user_data = response.json()
            current_user = user_data['user']
            
        except requests.RequestException:
            return jsonify({'message': 'Error validando token'}), 500
            
        return f(current_user, *args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'message': 'Token faltante'}), 401
        
        try:
            response = requests.post(f'{AUTH_SERVICE_URL}/validate-token', 
                                   headers={'Authorization': token})
            
            if response.status_code != 200:
                return jsonify({'message': 'Token inválido'}), 401
                
            user_data = response.json()
            current_user = user_data['user']
            
            if current_user['rol'] != 'admin':
                return jsonify({'message': 'Acceso denegado'}), 403
            
        except requests.RequestException:
            return jsonify({'message': 'Error validando token'}), 500
            
        return f(current_user, *args, **kwargs)
    return decorated

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'Order Service OK'})

@app.route('/orders', methods=['POST'])
@token_required
def create_order(current_user):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Obtener carrito activo del usuario
        cursor.execute("""
            SELECT id FROM carritos 
            WHERE usuario_id = %s AND activo = TRUE
            ORDER BY fecha_creacion DESC
            LIMIT 1
        """, (current_user['id'],))
        
        cart = cursor.fetchone()
        
        if not cart:
            cursor.close()
            conn.close()
            return jsonify({'error': 'No hay carrito activo'}), 400
        
        # Obtener items del carrito
        cursor.execute("""
            SELECT ci.*, p.nombre, p.iva, p.stock
            FROM carrito_items ci
            JOIN productos p ON ci.producto_id = p.id
            WHERE ci.carrito_id = %s AND p.activo = TRUE
        """, (cart['id'],))
        
        cart_items = cursor.fetchall()
        
        if not cart_items:
            cursor.close()
            conn.close()
            return jsonify({'error': 'El carrito está vacío'}), 400
        
        # Verificar stock disponible
        for item in cart_items:
            if item['cantidad'] > item['stock']:
                cursor.close()
                conn.close()
                return jsonify({
                    'error': f'Stock insuficiente para {item["nombre"]}. Disponible: {item["stock"]}'
                }), 400
        
        # Calcular totales
        total = sum(item['subtotal'] for item in cart_items)
        iva_total = sum((item['subtotal'] * item['iva']) / 100 for item in cart_items)
        
        # Crear pedido
        cursor.execute("""
            INSERT INTO pedidos (usuario_id, total, iva_total, estado)
            VALUES (%s, %s, %s, 'pendiente')
        """, (current_user['id'], total, iva_total))
        
        conn.commit()
        order_id = cursor.lastrowid
        
        # Crear detalles del pedido y actualizar stock
        for item in cart_items:
            cursor.execute("""
                INSERT INTO pedido_detalles (pedido_id, producto_id, cantidad, 
                                           precio_unitario, iva, subtotal)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                order_id,
                item['producto_id'],
                item['cantidad'],
                item['precio_unitario'],
                item['iva'],
                item['subtotal']
            ))
            
            # Actualizar stock del producto
            cursor.execute("""
                UPDATE productos 
                SET stock = stock - %s
                WHERE id = %s
            """, (item['cantidad'], item['producto_id']))
        
        # Desactivar carrito
        cursor.execute("""
            UPDATE carritos SET activo = FALSE WHERE id = %s
        """, (cart['id'],))
        
        # Eliminar items del carrito
        cursor.execute("""
            DELETE FROM carrito_items WHERE carrito_id = %s
        """, (cart['id'],))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            'message': 'Pedido creado exitosamente',
            'order_id': order_id,
            'total': total,
            'iva_total': iva_total
        }), 201
        
    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/orders', methods=['GET'])
@token_required
def get_orders(current_user):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Si es admin, ver todos los pedidos; si no, solo los propios
        if current_user['rol'] == 'admin':
            cursor.execute("""
                SELECT p.*, u.nombre as cliente_nombre, u.email as cliente_email
                FROM pedidos p
                JOIN usuarios u ON p.usuario_id = u.id
                ORDER BY p.fecha_pedido DESC
            """)
        else:
            cursor.execute("""
                SELECT * FROM pedidos 
                WHERE usuario_id = %s
                ORDER BY fecha_pedido DESC
            """, (current_user['id'],))
        
        orders = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify({'orders': orders})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/orders/<int:order_id>', methods=['GET'])
@token_required
def get_order_details(current_user, order_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Obtener pedido
        if current_user['rol'] == 'admin':
            cursor.execute("""
                SELECT p.*, u.nombre as cliente_nombre, u.email as cliente_email
                FROM pedidos p
                JOIN usuarios u ON p.usuario_id = u.id
                WHERE p.id = %s
            """, (order_id,))
        else:
            cursor.execute("""
                SELECT * FROM pedidos 
                WHERE id = %s AND usuario_id = %s
            """, (order_id, current_user['id']))
        
        order = cursor.fetchone()
        
        if not order:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Pedido no encontrado'}), 404
        
        # Obtener detalles del pedido
        cursor.execute("""
            SELECT pd.*, p.nombre as producto_nombre, p.foto
            FROM pedido_detalles pd
            JOIN productos p ON pd.producto_id = p.id
            WHERE pd.pedido_id = %s
            ORDER BY pd.id
        """, (order_id,))
        
        details = cursor.fetchall()
        cursor.close()
        conn.close()
        
        order['details'] = details
        
        return jsonify({'order': order})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/orders/<int:order_id>/status', methods=['PUT'])
@admin_required
def update_order_status(current_user, order_id):
    try:
        data = request.get_json()
        nuevo_estado = data.get('estado')
        
        estados_validos = ['pendiente', 'confirmado', 'enviado', 'entregado', 'cancelado']
        
        if nuevo_estado not in estados_validos:
            return jsonify({'error': 'Estado inválido'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE pedidos 
            SET estado = %s
            WHERE id = %s
        """, (nuevo_estado, order_id))
        
        if cursor.rowcount == 0:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Pedido no encontrado'}), 404
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Estado del pedido actualizado exitosamente'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/orders/stats', methods=['GET'])
@admin_required
def get_order_stats(current_user):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Estadísticas generales
        cursor.execute("""
            SELECT 
                COUNT(*) as total_pedidos,
                SUM(total) as total_ventas,
                AVG(total) as promedio_pedido
            FROM pedidos
        """)
        
        stats = cursor.fetchone()
        
        # Pedidos por estado
        cursor.execute("""
            SELECT estado, COUNT(*) as cantidad
            FROM pedidos
            GROUP BY estado
        """)
        
        status_stats = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'general_stats': stats,
            'status_stats': status_stats
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5004, host='0.0.0.0')