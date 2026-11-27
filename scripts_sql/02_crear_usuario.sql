-- Script 02: Creación del usuario de aplicación en MySQL
CREATE USER IF NOT EXISTS 'finanzas_user'@'localhost' IDENTIFIED BY 'Finanzas2026!';
CREATE USER IF NOT EXISTS 'finanzas_user'@'%' IDENTIFIED BY 'Finanzas2026!';
