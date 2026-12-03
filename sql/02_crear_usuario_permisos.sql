-- ============================================================
-- Script 2: Creación del usuario de la aplicación y sus permisos
-- Sistema de Gestión de Transporte (Django)
-- ============================================================
-- La aplicación NO se conecta como root. Usa un usuario propio,
-- "transporte_app", que solo tiene permisos sobre la base back_end1
-- (principio de mínimo privilegio): no puede ver ni modificar otras
-- bases de datos ni administrar el servidor MySQL.
--
-- Cómo ejecutarlo (como root o un usuario administrador de MySQL):
--   mysql -u root -p < sql/02_crear_usuario_permisos.sql
--
-- La contraseña debe ser la misma que DB_PASSWORD en el archivo .env
-- ============================================================

-- 1. Crear el usuario (solo puede conectarse desde este mismo equipo)
CREATE USER IF NOT EXISTS 'transporte_app'@'localhost'
    IDENTIFIED BY 'Transporte_App_2026!';

-- 2. Permisos sobre la base de datos de la aplicación
--    - SELECT, INSERT, UPDATE, DELETE: leer y modificar registros (CRUD y API)
--    - CREATE, ALTER, DROP, INDEX, REFERENCES: los necesita Django para
--      aplicar migraciones (crear/modificar tablas, índices y llaves foráneas)
GRANT SELECT, INSERT, UPDATE, DELETE,
      CREATE, ALTER, DROP, INDEX, REFERENCES
    ON back_end1.*
    TO 'transporte_app'@'localhost';

-- 3. (Opcional) Base de datos de pruebas que crea "python manage.py test"
GRANT ALL PRIVILEGES
    ON `test_back_end1`.*
    TO 'transporte_app'@'localhost';

-- 4. Aplicar los cambios de permisos
FLUSH PRIVILEGES;

-- 5. Verificar los permisos otorgados
SHOW GRANTS FOR 'transporte_app'@'localhost';
