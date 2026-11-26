-- Script 02: Creación de usuario de aplicación y asignación de permisos
CREATE USER IF NOT EXISTS 'finanzas_user'@'localhost' IDENTIFIED BY 'Finanzas2026!';
CREATE USER IF NOT EXISTS 'finanzas_user'@'%' IDENTIFIED BY 'Finanzas2026!';

GRANT ALL PRIVILEGES ON finanzas_db.* TO 'finanzas_user'@'localhost';
GRANT ALL PRIVILEGES ON finanzas_db.* TO 'finanzas_user'@'%';

FLUSH PRIVILEGES;
