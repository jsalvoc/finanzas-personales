-- Script 03: Asignación de permisos al usuario sobre la base de datos
GRANT ALL PRIVILEGES ON finanzas_db.* TO 'finanzas_user'@'localhost';
GRANT ALL PRIVILEGES ON finanzas_db.* TO 'finanzas_user'@'%';

FLUSH PRIVILEGES;
