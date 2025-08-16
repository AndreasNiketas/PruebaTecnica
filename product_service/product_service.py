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
        
        # Validar token con el servicio de autenticación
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
                return jsonify({'message': 'Acceso denegado. Se requieren permisos de administrador'}), 403
            
        except requests.RequestException:
            return jsonify({'message': 'Error validando token'}), 500
            
        return f(current_user, *args, **kwargs)
    return decorated

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'Product Service OK'})

# ENDPOINTS DE CATEGORÍAS
@app.route('/categories', methods=['GET'])
def get_categories():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT id, nombre, descripcion, activo, fecha_creacion
            FROM categorias WHERE activo = TRUE
            ORDER BY nombre
        """)
        
        categories = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify({'categories': categories})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/categories', methods=['POST'])
@admin_required
def create_category(current_user):
    try:
        data = request.get_json()
        nombre = data.get('nombre')
        descripcion = data.get('descripcion', '')
        
        if not nombre:
            return jsonify({'error': 'El nombre es requerido'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO categorias (nombre, descripcion)
            VALUES (%s, %s)
        """, (nombre, descripcion))
        
        conn.commit()
        category_id = cursor.lastrowid
        cursor.close()
        conn.close()
        
        return jsonify({
            'message': 'Categoría creada exitosamente',
            'category_id': category_id
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/categories/<int:category_id>', methods=['PUT'])
@admin_required
def update_category(current_user, category_id):
    try:
        data = request.get_json()
        nombre = data.get('nombre')
        descripcion = data.get('descripcion')
        
        if not nombre:
            return jsonify({'error': 'El nombre es requerido'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE categorias 
            SET nombre = %s, descripcion = %s
            WHERE id = %s AND activo = TRUE
        """, (nombre, descripcion, category_id))
        
        if cursor.rowcount == 0:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Categoría no encontrada'}), 404
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Categoría actualizada exitosamente'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/categories/<int:category_id>', methods=['DELETE'])
@admin_required
def delete_category(current_user, category_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Soft delete
        cursor.execute("""
            UPDATE categorias 
            SET activo = FALSE
            WHERE id = %s
        """, (category_id,))
        
        if cursor.rowcount == 0:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Categoría no encontrada'}), 404
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Categoría eliminada exitosamente'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ENDPOINTS DE PRODUCTOS
@app.route('/products', methods=['GET'])
def get_products():
    try:
        category_id = request.args.get('category_id')
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        query = """
            SELECT p.*, c.nombre as categoria_nombre
            FROM productos p
            LEFT JOIN categorias c ON p.categoria_id = c.id
            WHERE p.activo = TRUE
        """
        params = []
        
        if category_id:
            query += " AND p.categoria_id = %s"
            params.append(category_id)
            
        query += " ORDER BY p.fecha_creacion DESC"
        
        cursor.execute(query, params)
        products = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify({'products': products})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/products', methods=['POST'])
@admin_required
def create_product(current_user):
    try:
        data = request.get_json()
        
        required_fields = ['nombre', 'precio_unitario']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'El campo {field} es requerido'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO productos (nombre, descripcion, precio_unitario, iva, 
                                 peso, talla, foto, stock, categoria_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            data.get('nombre'),
            data.get('descripcion', ''),
            data.get('precio_unitario'),
            data.get('iva', 19.0),
            data.get('peso'),
            data.get('talla'),
            data.get('foto'),
            data.get('stock', 0),
            data.get('categoria_id')
        ))
        
        conn.commit()
        product_id = cursor.lastrowid
        cursor.close()
        conn.close()
        
        return jsonify({
            'message': 'Producto creado exitosamente',
            'product_id': product_id
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT p.*, c.nombre as categoria_nombre
            FROM productos p
            LEFT JOIN categorias c ON p.categoria_id = c.id
            WHERE p.id = %s AND p.activo = TRUE
        """, (product_id,))
        
        product = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not product:
            return jsonify({'error': 'Producto no encontrado'}), 404
        
        return jsonify({'product': product})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/products/<int:product_id>', methods=['PUT'])
@admin_required
def update_product(current_user, product_id):
    try:
        data = request.get_json()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Construir query dinámicamente
        fields = []
        values = []
        
        updatable_fields = ['nombre', 'descripcion', 'precio_unitario', 'iva', 
                           'peso', 'talla', 'foto', 'stock', 'categoria_id']
        
        for field in updatable_fields:
            if field in data:
                fields.append(f"{field} = %s")
                values.append(data[field])
        
        if not fields:
            return jsonify({'error': 'No se proporcionaron campos para actualizar'}), 400
        
        values.append(product_id)
        
        cursor.execute(f"""
            UPDATE productos 
            SET {', '.join(fields)}
            WHERE id = %s AND activo = TRUE
        """, values)
        
        if cursor.rowcount == 0:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Producto no encontrado'}), 404
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Producto actualizado exitosamente'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/products/<int:product_id>', methods=['DELETE'])
@admin_required
def delete_product(current_user, product_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE productos 
            SET activo = FALSE
            WHERE id = %s
        """, (product_id,))
        
        if cursor.rowcount == 0:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Producto no encontrado'}), 404
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Producto eliminado exitosamente'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5002, host='0.0.0.0')