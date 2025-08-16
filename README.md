# E-Commerce con Microservicios - Python & MySQL

## 📋 Descripción del Proyecto

Aplicación web de comercio electrónico desarrollada con arquitectura de microservicios usando Python y MySQL. Cada módulo del sistema está desacoplado y se comunica a través de APIs REST, asegurando escalabilidad y mantenibilidad.

### 🎯 Objetivo
Implementar una plataforma de venta de productos que permita gestionar usuarios, categorías, productos, carrito de compras y pedidos de forma modular y escalable.

## 🏗️ Arquitectura del Sistema

```
Frontend (HTML/JS) ←→ API Gateway ←→ Microservicios
                                    ├── Auth Service
                                    ├── Product Service  
                                    ├── Cart Service
                                    └── Order Service
                                            ↓
                                    MySQL Database
```

### 🔧 Microservicios

| Servicio | Puerto | Descripción |
|----------|--------|-------------|
| **API Gateway** | 5000 | Punto único de entrada, enruta peticiones |
| **Auth Service** | 5001 | Autenticación y autorización de usuarios |
| **Product Service** | 5002 | Gestión de productos y categorías |
| **Cart Service** | 5003 | Manejo del carrito de compras |
| **Order Service** | 5004 | Procesamiento y gestión de pedidos |

## 📊 Funcionalidades

### 👤 Módulo de Usuarios (Login)
- ✅ Iniciar sesión con usuario predeterminado
- ✅ Cerrar sesión
- ✅ Validación de tokens JWT
- ✅ Roles de usuario (admin/cliente)

### 🏠 Módulo Home
- ✅ Listado de productos disponibles
- ✅ Filtrado por categorías
- ✅ Búsqueda de productos
- ✅ Visualización con imágenes y precios

### 🏷️ Módulo de Categorías
- ✅ Crear, editar y eliminar categorías
- ✅ Ver productos por categoría
- ✅ Gestión completa para administradores

### 📦 Módulo de Productos
- ✅ Crear productos con nombre, descripción, precio, IVA
- ✅ Información adicional: foto, talla, peso
- ✅ Asociar productos a categorías
- ✅ Control de stock e inventario

### 🛒 Módulo Carrito de Compras
- ✅ Agregar productos con cantidades
- ✅ Editar cantidades del carrito
- ✅ Eliminar productos del carrito
- ✅ Cálculo automático de totales

### 📋 Módulo de Pedidos
- ✅ Visualizar compras realizadas
- ✅ Gestión de estados de pedido
- ✅ Detalles completos del pedido
- ✅ Panel administrativo para gestión

## 🛠️ Tecnologías Utilizadas

### Backend
- **Python 3.8+**: Lenguaje principal
- **Flask**: Framework web micro
- **MySQL**: Base de datos relacional
- **JWT**: Autenticación con tokens
- **bcrypt**: Hash de contraseñas
- **CORS**: Manejo de políticas de origen cruzado

### Herramientas
- **XAMPP**: Entorno de desarrollo local
- **phpMyAdmin**: Gestión de base de datos

## 📋 Requisitos del Sistema

### Software Requerido
- **Python 3.8** o superior
- **XAMPP** (Apache + MySQL + PHP)


### Dependencias Python
```bash
pip install flask flask-cors mysql-connector-python bcrypt PyJWT requests
```

## 🚀 Instalación y Configuración

### 1. Preparar el Entorno
```bash
# 1. Instalar XAMPP desde https://www.apachefriends.org/
# 2. Iniciar Apache y MySQL desde el panel de control de XAMPP
# 3. Clonar o descargar este proyecto
```

### 2. Configurar la Base de Datos
```bash
# 1. Abrir phpMyAdmin: http://localhost/phpmyadmin
# 2. Crear base de datos: ecommerce_db
# 3. Ejecutar el script: database_script.sql
```


### 4. Configurar Servicios
```bash
# Verificar configuración de base de datos en cada servicio:
# DB_CONFIG = {
#     'host': 'localhost',
#     'user': 'root',
#     'password': '',  # Contraseña de MySQL (vacía por defecto)
#     'database': 'ecommerce_db'
# }
```

## 🎮 Ejecución del Sistema

### Opción 1: Ejecución Automática
```bash
python start_services.py
```

### Opción 2: Ejecución Manual
```bash
# Terminal 1 - API Gateway
python gateway.py

# Terminal 2 - Servicio de Autenticación
python auth_service.py

# Terminal 3 - Servicio de Productos
python product_service.py

# Terminal 4 - Servicio de Carrito
python cart_service.py

# Terminal 5 - Servicio de Pedidos
python order_service.py
```

### 3. Acceso a la Aplicación
```bash
# Abrir en el navegador:
# Frontend: Abrir index.html
# Health Check: http://localhost:5000/health
```

## 👥 Usuarios por Defecto

| Usuario | Contraseña | Rol | Descripción |
|---------|------------|-----|-------------|
| `admin` | `123456` | admin | Administrador con acceso completo |
| `usuario1` | `123456` | cliente | Usuario cliente de prueba |

## 📡 API Endpoints

### Autenticación
```http
POST /api/auth/login          # Iniciar sesión
POST /api/auth/register       # Registrar usuario
POST /api/auth/validate-token # Validar token
```

### Productos
```http
GET    /api/products              # Listar productos
POST   /api/products              # Crear producto (admin)
GET    /api/products/{id}         # Obtener producto
PUT    /api/products/{id}         # Actualizar producto (admin)
DELETE /api/products/{id}         # Eliminar producto (admin)
```

### Categorías
```http
GET    /api/categories            # Listar categorías
POST   /api/categories            # Crear categoría (admin)
PUT    /api/categories/{id}       # Actualizar categoría (admin)
DELETE /api/categories/{id}       # Eliminar categoría (admin)
```

### Carrito
```http
GET    /api/cart                  # Obtener carrito
POST   /api/cart/add              # Agregar al carrito
PUT    /api/cart/update/{item_id} # Actualizar cantidad
DELETE /api/cart/remove/{item_id} # Eliminar del carrito
DELETE /api/cart/clear            # Vaciar carrito
```

### Pedidos
```http
GET  /api/orders                  # Listar pedidos
POST /api/orders                  # Crear pedido
GET  /api/orders/{id}             # Detalles del pedido
PUT  /api/orders/{id}/status      # Actualizar estado (admin)
GET  /api/orders/stats            # Estadísticas (admin)
```

## 🧪 Pruebas

### Ejecutar Pruebas Unitarias
```bash
python test_ecommerce.py
```

### Pruebas Manuales
1. **Login**: Probar con usuarios válidos e inválidos
2. **Productos**: Crear, editar, eliminar productos
3. **Carrito**: Agregar productos, modificar cantidades
4. **Pedidos**: Realizar compra completa
5. **Administración**: Gestionar categorías y pedidos



## 🐛 Solución de Problemas
### Error de Conexión a MySQL
```bash
# Verificar que MySQL esté ejecutándose
# Verificar credenciales en DB_CONFIG
# Verificar que existe la base de datos 'ecommerce_db'
```









