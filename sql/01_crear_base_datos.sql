-- ============================================================
-- Script 1: Creación de la base de datos "back_end1"
-- Sistema de Gestión de Transporte (Django)
-- ============================================================
-- Crea la base de datos y TODAS sus tablas, llaves primarias, llaves
-- foráneas e índices. Es la misma estructura que generan las migraciones
-- de Django (python manage.py migrate).
--
-- Cómo ejecutarlo (como root o un usuario administrador de MySQL):
--   mysql -u root -p < sql/01_crear_base_datos.sql
--
-- Incluye además los registros de la tabla django_migrations, para que
-- Django sepa que las tablas ya existen. Así, si después se ejecuta
-- "python manage.py migrate", no intenta crearlas de nuevo.
-- ============================================================

CREATE DATABASE IF NOT EXISTS back_end1
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

USE back_end1;

-- Las tablas se crean en orden alfabético: desactivamos temporalmente la
-- revisión de llaves foráneas para poder crear una tabla que apunta a otra
-- que todavía no existe (ej: evento -> viaje). Se reactiva al final.
SET FOREIGN_KEY_CHECKS = 0;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auditoria` (
  `id_auditoria` int NOT NULL AUTO_INCREMENT,
  `tabla_afectada` varchar(50) NOT NULL,
  `id_registro` int DEFAULT NULL,
  `accion` varchar(30) NOT NULL,
  `fecha_hora` datetime(6) NOT NULL,
  `detalle` longtext NOT NULL,
  `id_usuario` int NOT NULL,
  PRIMARY KEY (`id_auditoria`),
  KEY `auditoria_id_usuario_f941f997_fk_usuario_id_usuario` (`id_usuario`),
  CONSTRAINT `auditoria_id_usuario_f941f997_fk_usuario_id_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `conductor` (
  `id_conductor` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `apellido` varchar(100) NOT NULL,
  `rut` varchar(20) NOT NULL,
  `numero_licencia` varchar(50) NOT NULL,
  `tipo_licencia` varchar(20) NOT NULL,
  `fecha_vencimiento_licencia` date NOT NULL,
  `estado` varchar(20) NOT NULL,
  PRIMARY KEY (`id_conductor`),
  UNIQUE KEY `rut` (`rut`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_admin_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint unsigned NOT NULL,
  `change_message` longtext NOT NULL,
  `content_type_id` int DEFAULT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_gestion_t` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_gestion_t` FOREIGN KEY (`user_id`) REFERENCES `gestion_transporte_miusuario` (`id`),
  CONSTRAINT `django_admin_log_chk_1` CHECK ((`action_flag` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `estado_viaje` (
  `id_estado` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(50) NOT NULL,
  `descripcion` varchar(200) NOT NULL,
  PRIMARY KEY (`id_estado`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `evento` (
  `id_evento` int NOT NULL AUTO_INCREMENT,
  `tipo_evento` varchar(50) NOT NULL,
  `descripcion` longtext NOT NULL,
  `fecha_hora` datetime(6) NOT NULL,
  `estado_anterior` varchar(30) NOT NULL,
  `estado_nuevo` varchar(30) NOT NULL,
  `id_usuario` int NOT NULL,
  `id_viaje` int NOT NULL,
  PRIMARY KEY (`id_evento`),
  KEY `evento_id_usuario_33970f8a_fk_usuario_id_usuario` (`id_usuario`),
  KEY `evento_id_viaje_4f0dab20_fk_viaje_id_viaje` (`id_viaje`),
  CONSTRAINT `evento_id_usuario_33970f8a_fk_usuario_id_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `evento_id_viaje_4f0dab20_fk_viaje_id_viaje` FOREIGN KEY (`id_viaje`) REFERENCES `viaje` (`id_viaje`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `gestion_transporte_miusuario` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  `telefono` varchar(20) DEFAULT NULL,
  `fecha_nacimiento` date DEFAULT NULL,
  `biografia` longtext NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `gestion_transporte_miusuario_groups` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `miusuario_id` bigint NOT NULL,
  `group_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `gestion_transporte_miusu_miusuario_id_group_id_64597915_uniq` (`miusuario_id`,`group_id`),
  KEY `gestion_transporte_m_group_id_c541b198_fk_auth_grou` (`group_id`),
  CONSTRAINT `gestion_transporte_m_group_id_c541b198_fk_auth_grou` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `gestion_transporte_m_miusuario_id_1f0223c4_fk_gestion_t` FOREIGN KEY (`miusuario_id`) REFERENCES `gestion_transporte_miusuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `gestion_transporte_miusuario_user_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `miusuario_id` bigint NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `gestion_transporte_miusu_miusuario_id_permission__3dc967aa_uniq` (`miusuario_id`,`permission_id`),
  KEY `gestion_transporte_m_permission_id_8d9fcf00_fk_auth_perm` (`permission_id`),
  CONSTRAINT `gestion_transporte_m_miusuario_id_357a4744_fk_gestion_t` FOREIGN KEY (`miusuario_id`) REFERENCES `gestion_transporte_miusuario` (`id`),
  CONSTRAINT `gestion_transporte_m_permission_id_8d9fcf00_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `incidencia` (
  `id_incidencia` int NOT NULL AUTO_INCREMENT,
  `tipo` varchar(50) NOT NULL,
  `descripcion` longtext NOT NULL,
  `gravedad` varchar(20) NOT NULL,
  `fecha_hora` datetime(6) NOT NULL,
  `estado` varchar(30) NOT NULL,
  `id_usuario` int NOT NULL,
  `id_viaje` int NOT NULL,
  PRIMARY KEY (`id_incidencia`),
  KEY `incidencia_id_usuario_642490c3_fk_usuario_id_usuario` (`id_usuario`),
  KEY `incidencia_id_viaje_b89fc32c_fk_viaje_id_viaje` (`id_viaje`),
  CONSTRAINT `incidencia_id_usuario_642490c3_fk_usuario_id_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `incidencia_id_viaje_b89fc32c_fk_viaje_id_viaje` FOREIGN KEY (`id_viaje`) REFERENCES `viaje` (`id_viaje`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `parada` (
  `id_parada` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `ubicacion` varchar(200) NOT NULL,
  `orden` int NOT NULL,
  `hora_estimada` time(6) NOT NULL,
  `id_ruta` int NOT NULL,
  PRIMARY KEY (`id_parada`),
  KEY `parada_id_ruta_096b1fc2_fk_ruta_id_ruta` (`id_ruta`),
  CONSTRAINT `parada_id_ruta_096b1fc2_fk_ruta_id_ruta` FOREIGN KEY (`id_ruta`) REFERENCES `ruta` (`id_ruta`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `rol` (
  `id_rol` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(50) NOT NULL,
  `descripcion` varchar(200) NOT NULL,
  PRIMARY KEY (`id_rol`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ruta` (
  `id_ruta` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `origen` varchar(150) NOT NULL,
  `destino` varchar(150) NOT NULL,
  `distancia_km` decimal(10,2) NOT NULL,
  `duracion_estimada` int NOT NULL,
  `estado` varchar(20) NOT NULL,
  PRIMARY KEY (`id_ruta`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuario` (
  `id_usuario` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `apellido` varchar(100) NOT NULL,
  `email` varchar(150) NOT NULL,
  `password` varchar(255) NOT NULL,
  `estado` tinyint(1) NOT NULL,
  `id_rol` int NOT NULL,
  PRIMARY KEY (`id_usuario`),
  UNIQUE KEY `email` (`email`),
  KEY `usuario_id_rol_948a2916_fk_rol_id_rol` (`id_rol`),
  CONSTRAINT `usuario_id_rol_948a2916_fk_rol_id_rol` FOREIGN KEY (`id_rol`) REFERENCES `rol` (`id_rol`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `vehiculo` (
  `id_vehiculo` int NOT NULL AUTO_INCREMENT,
  `patente` varchar(10) NOT NULL,
  `tipo` varchar(50) NOT NULL,
  `marca` varchar(50) NOT NULL,
  `modelo` varchar(50) NOT NULL,
  `año` int NOT NULL,
  `capacidad` int NOT NULL,
  `kilometraje` decimal(10,2) NOT NULL,
  `estado` varchar(30) NOT NULL,
  `habilitado` tinyint(1) NOT NULL,
  PRIMARY KEY (`id_vehiculo`),
  UNIQUE KEY `patente` (`patente`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `viaje` (
  `id_viaje` int NOT NULL AUTO_INCREMENT,
  `fecha_viaje` date NOT NULL,
  `hora_salida_programada` time(6) NOT NULL,
  `hora_salida_real` time(6) DEFAULT NULL,
  `hora_llegada_programada` time(6) NOT NULL,
  `hora_llegada_real` time(6) DEFAULT NULL,
  `observaciones` longtext NOT NULL,
  `id_conductor` int NOT NULL,
  `id_estado` int NOT NULL,
  `id_ruta` int NOT NULL,
  `id_vehiculo` int NOT NULL,
  PRIMARY KEY (`id_viaje`),
  KEY `viaje_id_conductor_211de138_fk_conductor_id_conductor` (`id_conductor`),
  KEY `viaje_id_estado_baf41a22_fk_estado_viaje_id_estado` (`id_estado`),
  KEY `viaje_id_ruta_bfb74adf_fk_ruta_id_ruta` (`id_ruta`),
  KEY `viaje_id_vehiculo_70d24279_fk_vehiculo_id_vehiculo` (`id_vehiculo`),
  CONSTRAINT `viaje_id_conductor_211de138_fk_conductor_id_conductor` FOREIGN KEY (`id_conductor`) REFERENCES `conductor` (`id_conductor`),
  CONSTRAINT `viaje_id_estado_baf41a22_fk_estado_viaje_id_estado` FOREIGN KEY (`id_estado`) REFERENCES `estado_viaje` (`id_estado`),
  CONSTRAINT `viaje_id_ruta_bfb74adf_fk_ruta_id_ruta` FOREIGN KEY (`id_ruta`) REFERENCES `ruta` (`id_ruta`),
  CONSTRAINT `viaje_id_vehiculo_70d24279_fk_vehiculo_id_vehiculo` FOREIGN KEY (`id_vehiculo`) REFERENCES `vehiculo` (`id_vehiculo`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

-- ------------------------------------------------------------
-- Migraciones aplicadas (para que Django no intente recrear las tablas)
-- ------------------------------------------------------------
INSERT INTO `django_migrations` VALUES (1,'contenttypes','0001_initial',NOW(6));
INSERT INTO `django_migrations` VALUES (2,'contenttypes','0002_remove_content_type_name',NOW(6));
INSERT INTO `django_migrations` VALUES (3,'auth','0001_initial',NOW(6));
INSERT INTO `django_migrations` VALUES (4,'auth','0002_alter_permission_name_max_length',NOW(6));
INSERT INTO `django_migrations` VALUES (5,'auth','0003_alter_user_email_max_length',NOW(6));
INSERT INTO `django_migrations` VALUES (6,'auth','0004_alter_user_username_opts',NOW(6));
INSERT INTO `django_migrations` VALUES (7,'auth','0005_alter_user_last_login_null',NOW(6));
INSERT INTO `django_migrations` VALUES (8,'auth','0006_require_contenttypes_0002',NOW(6));
INSERT INTO `django_migrations` VALUES (9,'auth','0007_alter_validators_add_error_messages',NOW(6));
INSERT INTO `django_migrations` VALUES (10,'auth','0008_alter_user_username_max_length',NOW(6));
INSERT INTO `django_migrations` VALUES (11,'auth','0009_alter_user_last_name_max_length',NOW(6));
INSERT INTO `django_migrations` VALUES (12,'auth','0010_alter_group_name_max_length',NOW(6));
INSERT INTO `django_migrations` VALUES (13,'auth','0011_update_proxy_permissions',NOW(6));
INSERT INTO `django_migrations` VALUES (14,'auth','0012_alter_user_first_name_max_length',NOW(6));
INSERT INTO `django_migrations` VALUES (15,'gestion_transporte','0001_initial',NOW(6));
INSERT INTO `django_migrations` VALUES (16,'admin','0001_initial',NOW(6));
INSERT INTO `django_migrations` VALUES (17,'admin','0002_logentry_remove_auto_add',NOW(6));
INSERT INTO `django_migrations` VALUES (18,'admin','0003_logentry_add_action_flag_choices',NOW(6));
INSERT INTO `django_migrations` VALUES (19,'sessions','0001_initial',NOW(6));

SET FOREIGN_KEY_CHECKS = 1;
