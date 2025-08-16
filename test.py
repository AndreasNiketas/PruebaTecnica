import unittest
import json
import mysql.connector
from unittest.mock import patch, MagicMock
import sys
import os

# Agregar el directorio padre al path para importar los servicios
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Importar los servicios a testear
from auth_service import auth_service
from product_service import product_service
from cart_service import cart_service
from order_service import order_service

class TestAuthService(unittest.TestCase):
    """Pruebas unitarias para el servicio de autenticación"""
    
    def setUp(self):
        """Configuración inicial para cada test"""
        self.app = auth_service.app.test_client()
        self.app.testing = True
    
    def test_health_check(self):
        """Test del endpoint de health check"""
        response = self.app.get('/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('status', data)
        self.assertEqual(data['status'], 'Auth Service OK')
    
    @patch('auth_service.get_db_connection')
    def test_login_successful(self, mock_db):
        """Test de login exitoso"""
        # Mock de la base de datos
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_db.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        
        # Simular usuario encontrado
        mock_cursor.fetchone.return_value = {
            'id': 1,
            'username': 'admin',
            'password': '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewawmyRSlNZ0LZvS',
            'email': 'admin@test.com',
            'nombre': 'Administrator',
            'rol': 'admin',
            'activo': True
        }
        
        # Datos de login
        login_data = {
            'username': 'admin',
            'password': '123456'
        }
        
        response = self.app.post('/login',
                               data=json.dumps(login_data),
                               content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('token', data)
        self.assertIn('user', data)
        self.assertEqual(data['user']['username'], 'admin')
    
    @patch('auth_service.get_db_connection')
    def test_login_invalid_credentials(self, mock_db):
        """Test de login con credenciales inválidas"""
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_db.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        
        # Simular usuario no encontrado
        mock_cursor.fetchone.return_value = None
        
        login_data = {
            'username': 'invalid_user',
            'password': 'wrong_password'
        }
        
        response = self.app.post('/login',
                               data=json.dumps(login_data),
                               content_type='application/json')
        
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertIn('error', data)
    
    def test_login_missing_data(self):
        """Test de login con datos faltantes"""
        login_data = {
            'username': 'admin'
            # Falta password
        }
        
        response = self.app.post('/login',
                               data=json.dumps(login_data),
                               content_type='application/json')
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('error', data)

class TestProductService(unittest.TestCase):
    """Pruebas unitarias para el servicio de productos"""
    
    def setUp(self):
        self.app = product_service.app.test_client()
        self.app.testing = True
        self.valid_token = 'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.test'
    
    def test_health_check(self):
        """Test del endpoint de health check"""
        response = self.app.get('/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'Product Service OK')
    
    @patch('product_service.get_db_connection')
    def test_get_categories(self, mock_db):
        """Test de obtención de categorías"""
        # Devuelve un nuevo mock_cursor en cada llamada
        def cursor_factory(*args, **kwargs):
            mock_cursor = MagicMock()
            mock_cursor.fetchall.return_value = [
                {'id': 1, 'nombre': 'Electrónicos', 'descripcion': 'Dispositivos electrónicos', 'activo': True},
                {'id': 2, 'nombre': 'Ropa', 'descripcion': 'Prendas de vestir', 'activo': True}
            ]
            return mock_cursor
        mock_conn = MagicMock()
        mock_db.return_value = mock_conn
        mock_conn.cursor.side_effect = cursor_factory
        response = self.app.get('/categories')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('categories', data)
        self.assertEqual(len(data['categories']), 2)
    
    @patch('product_service.requests.post')
    @patch('product_service.get_db_connection')
    def test_create_category_success(self, mock_db, mock_requests):
        """Test de creación exitosa de categoría"""
        # Mock del servicio de auth
        mock_auth_response = MagicMock()
        mock_auth_response.status_code = 200
        mock_auth_response.json.return_value = {
            'valid': True,
            'user': {'id': 1, 'username': 'admin', 'rol': 'admin'}
        }
        mock_requests.return_value = mock_auth_response
        
        # Mock de la base de datos
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_db.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.lastrowid = 1
        
        category_data = {
            'nombre': 'Nueva Categoría',
            'descripcion': 'Descripción de prueba'
        }
        
        response = self.app.post('/categories',
                               data=json.dumps(category_data),
                               content_type='application/json',
                               headers={'Authorization': self.valid_token})
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertIn('category_id', data)
    
    @patch('product_service.get_db_connection')
    def test_get_products(self, mock_db):
        """Test de obtención de productos"""
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_db.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        
        # Mock de productos
        mock_cursor.fetchall.return_value = [
            {
                'id': 1,
                'nombre': 'Smartphone',
                'descripcion': 'Teléfono inteligente',
                'precio_unitario': 800000,
                'precio_con_iva': 952000,
                'stock': 10,
                'categoria_nombre': 'Electrónicos'
            }
        ]
        
        response = self.app.get('/products')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('products', data)

class TestCartService(unittest.TestCase):
    """Pruebas unitarias para el servicio de carrito"""
    
    def setUp(self):
        self.app = cart_service.app.test_client()
        self.app.testing = True
        self.valid_token = 'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.test'
    
    def test_health_check(self):
        """Test del endpoint de health check"""
        response = self.app.get('/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'Cart Service OK')
    
    def test_get_cart_without_token(self):
        """Test de obtener carrito sin token"""
        response = self.app.get('/cart')
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertIn('message', data)
    
    @patch('cart_service.requests.post')
    @patch('cart_service.get_db_connection')
    def test_add_to_cart_success(self, mock_db, mock_requests):
        """Test de agregar producto al carrito exitosamente"""
        # Mock del servicio de auth
        mock_auth_response = MagicMock()
        mock_auth_response.status_code = 200
        mock_auth_response.json.return_value = {
            'valid': True,
            'user': {'id': 1, 'username': 'user', 'rol': 'cliente'}
        }
        mock_requests.return_value = mock_auth_response
        
        # Mock de la base de datos
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_db.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        
        # Mock del producto
        mock_cursor.fetchone.side_effect = [
            {'id': 1, 'nombre': 'Producto Test', 'precio_con_iva': 100000, 'stock': 10},  # Producto
            {'id': 1},  # Carrito
            None  # Item no existe en carrito
        ]
        mock_cursor.lastrowid = 1
        
        cart_item = {
            'producto_id': 1,
            'cantidad': 2
        }
        
        response = self.app.post('/cart/add',
                               data=json.dumps(cart_item),
                               content_type='application/json',
                               headers={'Authorization': self.valid_token})
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('message', data)
    
    @patch('cart_service.requests.post')
    @patch('cart_service.get_db_connection')
    def test_add_to_cart_insufficient_stock(self, mock_db, mock_requests):
        """Test de agregar producto con stock insuficiente"""
        mock_auth_response = MagicMock()
        mock_auth_response.status_code = 200
        mock_auth_response.json.return_value = {
            'valid': True,
            'user': {'id': 1, 'username': 'user', 'rol': 'cliente'}
        }
        mock_requests.return_value = mock_auth_response
        def cursor_factory(*args, **kwargs):
            mock_cursor = MagicMock()
            # El endpoint hace dos fetchone: producto y item existente
            mock_cursor.fetchone.side_effect = [
                {
                    'id': 1, 
                    'nombre': 'Producto Test', 
                    'precio_con_iva': 100000, 
                    'stock': 1
                },
                None
            ]
            return mock_cursor
        mock_conn = MagicMock()
        mock_db.return_value = mock_conn
        mock_conn.cursor.side_effect = cursor_factory
        response = self.app.post('/cart/add',
                               data=json.dumps({'producto_id': 1, 'cantidad': 5}),
                               content_type='application/json',
                               headers={'Authorization': self.valid_token})
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('error', data)
        self.assertIn('Stock insuficiente', data['error'])

class TestOrderService(unittest.TestCase):
    """Pruebas unitarias para el servicio de pedidos"""
    
    def setUp(self):
        self.app = order_service.app.test_client()
        self.app.testing = True
        self.valid_token = 'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.test'
    
    def test_health_check(self):
        """Test del endpoint de health check"""
        response = self.app.get('/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'Order Service OK')
    
    @patch('order_service.requests.post')
    @patch('order_service.get_db_connection')
    def test_create_order_success(self, mock_db, mock_requests):
        """Test de creación exitosa de pedido"""
        mock_auth_response = MagicMock()
        mock_auth_response.status_code = 200
        mock_auth_response.json.return_value = {
            'valid': True,
            'user': {'id': 1, 'username': 'user', 'rol': 'cliente'}
        }
        mock_requests.return_value = mock_auth_response
        def cursor_factory(*args, **kwargs):
            mock_cursor = MagicMock()
            mock_cursor.fetchone.side_effect = [
                {'id': 1},  # Carrito existe
            ]
            mock_cursor.fetchall.side_effect = [
                [
                    {
                        'producto_id': 1,
                        'cantidad': 2,
                        'precio_unitario': 100000,
                        'subtotal': 200000,
                        'iva': 19,
                        'stock': 10,
                        'nombre': 'Producto Test'
                    }
                ]
            ]
            mock_cursor.lastrowid = 1
            return mock_cursor
        mock_conn = MagicMock()
        mock_db.return_value = mock_conn
        mock_conn.cursor.side_effect = cursor_factory
        response = self.app.post('/orders',
                               headers={'Authorization': self.valid_token})
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertIn('order_id', data)
        self.assertIn('total', data)
    
    @patch('order_service.requests.post')
    @patch('order_service.get_db_connection')
    def test_create_order_empty_cart(self, mock_db, mock_requests):
        """Test de creación de pedido con carrito vacío"""
        mock_auth_response = MagicMock()
        mock_auth_response.status_code = 200
        mock_auth_response.json.return_value = {
            'valid': True,
            'user': {'id': 1, 'username': 'user', 'rol': 'cliente'}
        }
        mock_requests.return_value = mock_auth_response
        def cursor_factory(*args, **kwargs):
            mock_cursor = MagicMock()
            mock_cursor.fetchone.side_effect = [
                {'id': 1},  # Carrito existe
            ]
            mock_cursor.fetchall.side_effect = [
                []  # Sin items
            ]
            return mock_cursor
        mock_conn = MagicMock()
        mock_db.return_value = mock_conn
        mock_conn.cursor.side_effect = cursor_factory
        response = self.app.post('/orders',
                               headers={'Authorization': self.valid_token})
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('error', data)
        self.assertIn('vacío', data['error'])

class TestIntegration(unittest.TestCase):
    """Pruebas de integración entre servicios"""
    
    def setUp(self):
        """Configuración para pruebas de integración"""
        pass
    
    def test_service_communication(self):
        """Test básico de comunicación entre servicios"""
        # Esta prueba requeriría que los servicios estén ejecutándose
        # Se puede implementar con mocks o con servicios reales
        pass
    
    def test_database_connection(self):
        """Test de conexión a la base de datos"""
        try:
            # Intentar conectar con la configuración real
            conn = mysql.connector.connect(
                host='localhost',
                user='root',
                password='',
                database='ecommerce_db'
            )
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            
            self.assertEqual(result[0], 1)
        except mysql.connector.Error:
            self.skipTest("Base de datos no disponible para testing")

# Clase para ejecutar todas las pruebas
class TestRunner:
    """Ejecutor de pruebas con reporte"""
    
    @staticmethod
    def run_all_tests():
        """Ejecuta todas las pruebas y genera reporte"""
        # Crear test suite
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()
        
        # Agregar tests de cada clase
        suite.addTests(loader.loadTestsFromTestCase(TestAuthService))
        suite.addTests(loader.loadTestsFromTestCase(TestProductService))
        suite.addTests(loader.loadTestsFromTestCase(TestCartService))
        suite.addTests(loader.loadTestsFromTestCase(TestOrderService))
        suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
        
        # Ejecutar tests
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        
        # Reporte final
        print("\n" + "="*60)
        print("REPORTE FINAL DE PRUEBAS UNITARIAS")
        print("="*60)
        print(f"Tests ejecutados: {result.testsRun}")
        print(f"Tests exitosos: {result.testsRun - len(result.failures) - len(result.errors)}")
        print(f"Fallas: {len(result.failures)}")
        print(f"Errores: {len(result.errors)}")
        
        if result.failures:
            print("\nFALLAS:")
            for test, traceback in result.failures:
                print(f"- {test}: {traceback}")
        
        if result.errors:
            print("\nERRORES:")
            for test, traceback in result.errors:
                print(f"- {test}: {traceback}")
        
        success_rate = ((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun) * 100
        print(f"\nTasa de éxito: {success_rate:.1f}%")
        
        return result.wasSuccessful()

if __name__ == '__main__':
    print("🧪 EJECUTANDO PRUEBAS UNITARIAS DEL E-COMMERCE")
    print("="*60)
    
    # Verificar dependencias
    try:
        import mysql.connector
        import jwt
        import bcrypt
        print("✅ Dependencias verificadas")
    except ImportError as e:
        print(f"❌ Faltan dependencias: {e}")
        exit(1)
    
    # Ejecutar pruebas
    success = TestRunner.run_all_tests()
    
    if success:
        print("\n🎉 ¡Todas las pruebas pasaron exitosamente!")
        exit(0)
    else:
        print("\n❌ Algunas pruebas fallaron. Revisar el código.")
        exit(1)