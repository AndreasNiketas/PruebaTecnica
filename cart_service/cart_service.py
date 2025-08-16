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

def get_or_create_cart(user_id):
    """Obtiene el carrito activo del usuario o crea uno nuevo"""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Buscar carrito activo
    cursor.execute("""
        SELECT id FROM carritos 
        WHERE usuario_id = %s AND activo = TRUE
        ORDER BY fecha_creacion DESC
        LIMIT 1
    """, (user_id,))
    
    cart = cursor.fetchone()
    
    if not cart:
        # Crear nuevo carrito
        cursor.execute("""
            INSERT INTO carritos (usuario_id) VALUES (%s)
        """, (user_id,))
        conn.commit()
        cart_id = cursor.lastrowid
    else:
        cart_id = cart['id']
    
    cursor.close()
    conn.close()
    return cart_id

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'Cart Service OK'})

@app.route('/cart', methods=['GET'])
@token_required
def get_cart(current_user):
    try:
        cart_id = get_or_create_cart(current_user['id'])
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT ci.*, p.nombre as producto_nombre, p.foto, p.precio_con_iva,
                   p.stock, c.nombre as categoria_nombre
            FROM carrito_items ci
            JOIN productos p ON ci.producto_id = p.id
            LEFT JOIN categorias c ON p.categoria_id = c.id
            WHERE ci.carrito_id = %s AND p.activo = TRUE
            ORDER BY ci.fecha_agregado DESC
        """, (cart_id,))
        
        items = cursor.fetchall()
        
        # Calcular totales
        total_items = sum(item['cantidad'] for item in items)
        subtotal = sum(item['subtotal'] for item in items)
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'cart_id': cart_id,
            'items': items,
            'total_items': total_items,
            'subtotal': subtotal
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/cart/add', methods=['POST'])
@token_required
def add_to_cart(current_user):
    try:
        data = request.get_json()
        producto_id = data.get('producto_id')
        cantidad = data.get('cantidad', 1)
        
        if not producto_id:
            return jsonify({'error': 'ID del producto es requerido'}), 400
        
        if cantidad <= 0:
            return jsonify({'error': 'La cantidad debe ser mayor a 0'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Verificar que el producto existe y obtener su precio
        cursor.execute("""
            SELECT id, nombre, precio_con_iva, stock
            FROM productos 
            WHERE id = %s AND activo = TRUE
        """, (producto_id,))
        
        producto = cursor.fetchone()
        
        if not producto:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Producto no encontrado'}), 404
        
        if producto['stock'] < cantidad:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Stock insuficiente'}), 400
        
        cart_id = get_or_create_cart(current_user['id'])
        
        # Verificar si el producto ya está en el carrito
        cursor.execute("""
            SELECT id, cantidad FROM carrito_items
            WHERE carrito_id = %s AND producto_id = %s
        """, (cart_id, producto_id))
        
        existing_item = cursor.fetchone()
        
        if existing_item:
            # Actualizar cantidad existente
            nueva_cantidad = existing_item['cantidad'] + cantidad
            
            if nueva_cantidad > producto['stock']:
                cursor.close()
                conn.close()
                return jsonify({'error': 'Stock insuficiente para la cantidad total'}), 400
            
            cursor.execute("""
                UPDATE carrito_items 
                SET cantidad = %s
                WHERE id = %s
            """, (nueva_cantidad, existing_item['id']))
        else:
            # Agregar nuevo item
            cursor.execute("""
                INSERT INTO carrito_items (carrito_id, producto_id, cantidad, precio_unitario)
                VALUES (%s, %s, %s, %s)
            """, (cart_id, producto_id, cantidad, producto['precio_con_iva']))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Producto agregado al carrito exitosamente'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/cart/update/<int:item_id>', methods=['PUT'])
@token_required
def update_cart_item(current_user, item_id):
    try:
        data = request.get_json()
        cantidad = data.get('cantidad')
        
        if cantidad is None or cantidad <= 0:
            return jsonify({'error': 'Cantidad inválida'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Verificar que el item pertenece al usuario y obtener info del producto
        cursor.execute("""
            SELECT ci.*, p.stock
            FROM carrito_items ci
            JOIN carritos c ON ci.carrito_id = c.id
            JOIN productos p ON ci.producto_id = p.id
            WHERE ci.id = %s AND c.usuario_id = %s AND c.activo = TRUE
        """, (item_id, current_user['id']))
        
        item = cursor.fetchone()
        
        if not item:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Item no encontrado'}), 404
        
        if cantidad > item['stock']:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Stock insuficiente'}), 400
        
        cursor.execute("""
            UPDATE carrito_items 
            SET cantidad = %s
            WHERE id = %s
        """, (cantidad, item_id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Cantidad actualizada exitosamente'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/cart/remove/<int:item_id>', methods=['DELETE'])
@token_required
def remove_cart_item(current_user, item_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Verificar que el item pertenece al usuario
        cursor.execute("""
            DELETE ci FROM carrito_items ci
            JOIN carritos c ON ci.carrito_id = c.id
            WHERE ci.id = %s AND c.usuario_id = %s AND c.activo = TRUE
        """, (item_id, current_user['id']))
        
        if cursor.rowcount == 0:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Item no encontrado'}), 404
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Producto eliminado del carrito'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/cart/clear', methods=['DELETE'])
@token_required
def clear_cart(current_user):
    try:
        cart_id = get_or_create_cart(current_user['id'])
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            DELETE FROM carrito_items WHERE carrito_id = %s
        """, (cart_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Carrito vaciado exitosamente'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5003, host='0.0.0.0')
