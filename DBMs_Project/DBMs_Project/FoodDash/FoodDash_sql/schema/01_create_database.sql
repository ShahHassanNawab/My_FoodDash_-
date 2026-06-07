-- ================================================================
-- FoodDash Database — Schema Definition
-- File    : 01_create_database.sql
-- Purpose : Creates the database and sets character encoding
-- MySQL   : 8.0+
-- ================================================================

-- Drop and recreate cleanly (useful during development)
DROP DATABASE IF EXISTS fooddash;
CREATE DATABASE fooddash
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE fooddash;
