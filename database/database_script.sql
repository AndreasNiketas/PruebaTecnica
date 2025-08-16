-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 15-08-2025 a las 19:31:50
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `ecommerce_db`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `carritos`
--

CREATE TABLE `carritos` (
  `id` int(11) NOT NULL,
  `usuario_id` int(11) NOT NULL,
  `fecha_creacion` timestamp NOT NULL DEFAULT current_timestamp(),
  `activo` tinyint(1) DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `carritos`
--

INSERT INTO `carritos` (`id`, `usuario_id`, `fecha_creacion`, `activo`) VALUES
(1, 1, '2025-08-13 18:31:12', 0),
(2, 1, '2025-08-13 18:33:02', 0),
(3, 1, '2025-08-13 19:18:16', 0),
(4, 2, '2025-08-13 19:27:28', 0),
(5, 2, '2025-08-13 19:28:00', 0),
(6, 1, '2025-08-13 19:44:54', 0),
(7, 1, '2025-08-13 19:46:04', 0),
(8, 1, '2025-08-13 19:49:34', 0),
(9, 1, '2025-08-13 19:51:38', 0),
(10, 1, '2025-08-13 19:51:54', 0),
(11, 1, '2025-08-13 19:55:24', 0),
(12, 1, '2025-08-13 19:58:21', 0),
(13, 2, '2025-08-15 00:35:08', 1);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `carrito_items`
--

CREATE TABLE `carrito_items` (
  `id` int(11) NOT NULL,
  `carrito_id` int(11) NOT NULL,
  `producto_id` int(11) NOT NULL,
  `cantidad` int(11) NOT NULL DEFAULT 1,
  `precio_unitario` decimal(10,2) NOT NULL,
  `subtotal` decimal(10,2) GENERATED ALWAYS AS (`cantidad` * `precio_unitario`) STORED,
  `fecha_agregado` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `categorias`
--

CREATE TABLE `categorias` (
  `id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `descripcion` text DEFAULT NULL,
  `activo` tinyint(1) DEFAULT 1,
  `fecha_creacion` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `categorias`
--

INSERT INTO `categorias` (`id`, `nombre`, `descripcion`, `activo`, `fecha_creacion`) VALUES
(1, 'Electrónicos', 'Dispositivos electrónicos y gadgets', 1, '2025-08-13 18:17:11'),
(2, 'Ropa', 'Prendas de vestir para todas las edades', 1, '2025-08-13 18:17:11'),
(3, 'Calzado', 'Zapatos, tenis y sandalias', 1, '2025-08-13 18:17:11'),
(4, 'Hogar', 'Artículos para el hogar y decoración', 1, '2025-08-13 18:17:11'),
(5, 'Juegos', 'Xbox y eso', 0, '2025-08-13 18:32:15'),
(6, 'Juegos', 'Xbox y eso', 1, '2025-08-13 18:32:16'),
(7, 'Nueva Categoría', 'Descripción de prueba', 0, '2025-08-13 19:42:09'),
(8, 'Nueva Categoría', 'Descripción de prueba', 0, '2025-08-13 19:44:54'),
(9, 'Nueva Categoría', 'Descripción de prueba', 0, '2025-08-13 19:46:04'),
(10, 'Nueva Categoría', 'Descripción de prueba', 0, '2025-08-13 19:49:34'),
(11, 'Nueva Categoría', 'Descripción de prueba', 0, '2025-08-13 19:51:38'),
(12, 'Nueva Categoría', 'Descripción de prueba', 0, '2025-08-13 19:51:54'),
(13, 'Libros', '', 0, '2025-08-13 19:59:32'),
(14, 'Libros', '', 0, '2025-08-13 19:59:33'),
(15, 'Libros', 'a', 1, '2025-08-13 19:59:35'),
(16, 'Nueva Categoría', 'Descripción de prueba', 1, '2025-08-15 17:27:48'),
(17, 'Nueva Categoría', 'Descripción de prueba', 1, '2025-08-15 17:27:56');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `pedidos`
--

CREATE TABLE `pedidos` (
  `id` int(11) NOT NULL,
  `usuario_id` int(11) NOT NULL,
  `total` decimal(10,2) NOT NULL,
  `iva_total` decimal(10,2) NOT NULL,
  `estado` enum('pendiente','confirmado','enviado','entregado','cancelado') DEFAULT 'pendiente',
  `fecha_pedido` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `pedidos`
--

INSERT INTO `pedidos` (`id`, `usuario_id`, `total`, `iva_total`, `estado`, `fecha_pedido`) VALUES
(1, 1, 892500.00, 169575.00, 'pendiente', '2025-08-13 18:32:53'),
(2, 1, 315350.00, 59916.50, 'pendiente', '2025-08-13 19:18:09'),
(3, 2, 5950.00, 1130.50, 'pendiente', '2025-08-13 19:27:54'),
(4, 1, 8591800.00, 1632442.00, 'pendiente', '2025-08-13 19:42:09'),
(5, 1, 6664000.00, 1266160.00, 'pendiente', '2025-08-13 19:44:54'),
(6, 1, 6664000.00, 1266160.00, 'pendiente', '2025-08-13 19:46:04'),
(7, 1, 6664000.00, 1266160.00, 'pendiente', '2025-08-13 19:49:34'),
(8, 1, 6664000.00, 1266160.00, 'pendiente', '2025-08-13 19:51:38'),
(9, 1, 6664000.00, 1266160.00, 'entregado', '2025-08-13 19:51:54'),
(10, 1, 339150.00, 64438.50, 'confirmado', '2025-08-13 19:58:14'),
(11, 2, 4284000.00, 813960.00, 'pendiente', '2025-08-15 00:35:07'),
(12, 1, 4760000.00, 904400.00, 'pendiente', '2025-08-15 17:27:48');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `pedido_detalles`
--

CREATE TABLE `pedido_detalles` (
  `id` int(11) NOT NULL,
  `pedido_id` int(11) NOT NULL,
  `producto_id` int(11) NOT NULL,
  `cantidad` int(11) NOT NULL,
  `precio_unitario` decimal(10,2) NOT NULL,
  `iva` decimal(5,2) NOT NULL,
  `subtotal` decimal(10,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `pedido_detalles`
--

INSERT INTO `pedido_detalles` (`id`, `pedido_id`, `producto_id`, `cantidad`, `precio_unitario`, `iva`, `subtotal`) VALUES
(1, 1, 5, 3, 297500.00, 19.00, 892500.00),
(2, 2, 6, 2, 5950.00, 19.00, 11900.00),
(3, 2, 4, 1, 142800.00, 19.00, 142800.00),
(4, 2, 3, 3, 53550.00, 19.00, 160650.00),
(5, 3, 6, 1, 5950.00, 19.00, 5950.00),
(6, 4, 6, 1, 5950.00, 19.00, 5950.00),
(7, 4, 2, 1, 1428000.00, 19.00, 1428000.00),
(8, 4, 3, 1, 53550.00, 19.00, 53550.00),
(9, 4, 4, 1, 142800.00, 19.00, 142800.00),
(10, 4, 5, 1, 297500.00, 19.00, 297500.00),
(11, 4, 1, 7, 952000.00, 19.00, 6664000.00),
(12, 5, 1, 7, 952000.00, 19.00, 6664000.00),
(13, 6, 1, 7, 952000.00, 19.00, 6664000.00),
(14, 7, 1, 7, 952000.00, 19.00, 6664000.00),
(15, 8, 1, 7, 952000.00, 19.00, 6664000.00),
(16, 9, 1, 7, 952000.00, 19.00, 6664000.00),
(17, 10, 6, 57, 5950.00, 19.00, 339150.00),
(18, 11, 1, 3, 952000.00, 19.00, 2856000.00),
(19, 11, 2, 1, 1428000.00, 19.00, 1428000.00),
(20, 12, 1, 5, 952000.00, 19.00, 4760000.00);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `productos`
--

CREATE TABLE `productos` (
  `id` int(11) NOT NULL,
  `nombre` varchar(200) NOT NULL,
  `descripcion` text DEFAULT NULL,
  `precio_unitario` decimal(10,2) NOT NULL,
  `iva` decimal(5,2) DEFAULT 19.00,
  `precio_con_iva` decimal(10,2) GENERATED ALWAYS AS (`precio_unitario` * (1 + `iva` / 100)) STORED,
  `peso` decimal(8,3) DEFAULT NULL,
  `talla` varchar(10) DEFAULT NULL,
  `foto` varchar(255) DEFAULT NULL,
  `stock` int(11) DEFAULT 0,
  `categoria_id` int(11) DEFAULT NULL,
  `activo` tinyint(1) DEFAULT 1,
  `fecha_creacion` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `productos`
--

INSERT INTO `productos` (`id`, `nombre`, `descripcion`, `precio_unitario`, `iva`, `peso`, `talla`, `foto`, `stock`, `categoria_id`, `activo`, `fecha_creacion`) VALUES
(1, 'Smartphone Samsung Galaxy', 'Teléfono inteligente con pantalla de 6.1 pulgadas', 800000.00, 19.00, 0.180, NULL, 'smartphone.jpg', 0, 1, 1, '2025-08-13 18:17:11'),
(2, 'Laptop Dell Inspiron', 'Laptop con procesador Intel i5 y 8GB RAM', 1200000.00, 19.00, 2.500, NULL, 'laptop.jpg', 23, 1, 1, '2025-08-13 18:17:11'),
(3, 'Camiseta Polo', 'Camiseta polo de algodón 100%', 45000.00, 19.00, 0.200, 'M', 'polo.jpg', 96, 2, 1, '2025-08-13 18:17:11'),
(4, 'Jeans Levis', 'Pantalón jean clásico', 120000.00, 19.00, 0.500, '32', 'jeans.jpg', 73, 2, 1, '2025-08-13 18:17:11'),
(5, 'Nike Air Max', 'Tenis deportivos cómodos', 250000.00, 19.00, 0.400, '42', 'nike.jpg', 26, 3, 1, '2025-08-13 18:17:11'),
(6, 'Halo 5', 'Un juego de la saga', 5000.00, 19.00, 2.000, NULL, 'https://i.pinimg.com/originals/91/1c/cc/911ccc5abb6806944ad983a4528d0231.jpg', 0, 6, 1, '2025-08-13 18:38:56'),
(7, 'Halo 5-free', 'AHA', 20.00, 19.00, 0.200, 'M', NULL, 0, NULL, 1, '2025-08-13 20:02:55');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuarios`
--

CREATE TABLE `usuarios` (
  `id` int(11) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `email` varchar(100) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `rol` enum('admin','cliente') DEFAULT 'cliente',
  `fecha_creacion` timestamp NOT NULL DEFAULT current_timestamp(),
  `activo` tinyint(1) DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `usuarios`
--

INSERT INTO `usuarios` (`id`, `username`, `password`, `email`, `nombre`, `rol`, `fecha_creacion`, `activo`) VALUES
(1, 'admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewawmyRSlNZ0LZvS', 'admin@ecommerce.com', 'Administrador', 'admin', '2025-08-13 18:17:11', 1),
(2, 'usuario1', '12345', 'usuario1@test.com', 'Usuario Test', 'cliente', '2025-08-13 18:17:11', 1);

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `carritos`
--
ALTER TABLE `carritos`
  ADD PRIMARY KEY (`id`),
  ADD KEY `usuario_id` (`usuario_id`);

--
-- Indices de la tabla `carrito_items`
--
ALTER TABLE `carrito_items`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `unique_carrito_producto` (`carrito_id`,`producto_id`),
  ADD KEY `producto_id` (`producto_id`);

--
-- Indices de la tabla `categorias`
--
ALTER TABLE `categorias`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `pedidos`
--
ALTER TABLE `pedidos`
  ADD PRIMARY KEY (`id`),
  ADD KEY `usuario_id` (`usuario_id`);

--
-- Indices de la tabla `pedido_detalles`
--
ALTER TABLE `pedido_detalles`
  ADD PRIMARY KEY (`id`),
  ADD KEY `pedido_id` (`pedido_id`),
  ADD KEY `producto_id` (`producto_id`);

--
-- Indices de la tabla `productos`
--
ALTER TABLE `productos`
  ADD PRIMARY KEY (`id`),
  ADD KEY `categoria_id` (`categoria_id`);

--
-- Indices de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`),
  ADD UNIQUE KEY `email` (`email`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `carritos`
--
ALTER TABLE `carritos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=14;

--
-- AUTO_INCREMENT de la tabla `carrito_items`
--
ALTER TABLE `carrito_items`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=23;

--
-- AUTO_INCREMENT de la tabla `categorias`
--
ALTER TABLE `categorias`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=18;

--
-- AUTO_INCREMENT de la tabla `pedidos`
--
ALTER TABLE `pedidos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- AUTO_INCREMENT de la tabla `pedido_detalles`
--
ALTER TABLE `pedido_detalles`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=21;

--
-- AUTO_INCREMENT de la tabla `productos`
--
ALTER TABLE `productos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `carritos`
--
ALTER TABLE `carritos`
  ADD CONSTRAINT `carritos_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`) ON DELETE CASCADE;

--
-- Filtros para la tabla `carrito_items`
--
ALTER TABLE `carrito_items`
  ADD CONSTRAINT `carrito_items_ibfk_1` FOREIGN KEY (`carrito_id`) REFERENCES `carritos` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `carrito_items_ibfk_2` FOREIGN KEY (`producto_id`) REFERENCES `productos` (`id`) ON DELETE CASCADE;

--
-- Filtros para la tabla `pedidos`
--
ALTER TABLE `pedidos`
  ADD CONSTRAINT `pedidos_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`) ON DELETE CASCADE;

--
-- Filtros para la tabla `pedido_detalles`
--
ALTER TABLE `pedido_detalles`
  ADD CONSTRAINT `pedido_detalles_ibfk_1` FOREIGN KEY (`pedido_id`) REFERENCES `pedidos` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `pedido_detalles_ibfk_2` FOREIGN KEY (`producto_id`) REFERENCES `productos` (`id`) ON DELETE CASCADE;

--
-- Filtros para la tabla `productos`
--
ALTER TABLE `productos`
  ADD CONSTRAINT `productos_ibfk_1` FOREIGN KEY (`categoria_id`) REFERENCES `categorias` (`id`) ON DELETE SET NULL;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
