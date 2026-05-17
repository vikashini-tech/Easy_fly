-- Easy Fly Airport Management System - Complete Database Setup
-- This script creates all necessary tables and inserts sample data

-- Drop database if exists and create fresh
DROP DATABASE IF EXISTS easy_fly_db;
CREATE DATABASE easy_fly_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE easy_fly_db;

-- Users table
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    phone VARCHAR(20),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL
);

-- Airlines table
CREATE TABLE airlines (
    id INT AUTO_INCREMENT PRIMARY KEY,
    airline_code VARCHAR(3) NOT NULL UNIQUE,
    airline_name VARCHAR(100) NOT NULL,
    country VARCHAR(50),
    is_active BOOLEAN DEFAULT TRUE
);

-- Airports table
CREATE TABLE airports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    airport_code VARCHAR(3) NOT NULL UNIQUE,
    airport_name VARCHAR(100) NOT NULL,
    city VARCHAR(50) NOT NULL,
    country VARCHAR(50) NOT NULL,
    timezone VARCHAR(50) DEFAULT 'Asia/Kolkata',
    is_active BOOLEAN DEFAULT TRUE
);

-- Flights table
CREATE TABLE flights (
    id INT AUTO_INCREMENT PRIMARY KEY,
    flight_number VARCHAR(10) NOT NULL,
    airline_id INT,
    departure_airport_id INT,
    arrival_airport_id INT,
    scheduled_departure DATETIME NOT NULL,
    scheduled_arrival DATETIME NOT NULL,
    estimated_departure DATETIME NULL,
    estimated_arrival DATETIME NULL,
    actual_departure DATETIME NULL,
    actual_arrival DATETIME NULL,
    status ENUM('Scheduled', 'On Time', 'Delayed', 'Boarding', 'Departed', 'Arrived', 'Cancelled', 'Diverted') DEFAULT 'Scheduled',
    departure_terminal VARCHAR(5) DEFAULT '1',
    arrival_terminal VARCHAR(5) DEFAULT '1',
    departure_gate VARCHAR(10),
    arrival_gate VARCHAR(10),
    baggage_claim VARCHAR(20),
    aircraft_type VARCHAR(10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (airline_id) REFERENCES airlines(id),
    FOREIGN KEY (departure_airport_id) REFERENCES airports(id),
    FOREIGN KEY (arrival_airport_id) REFERENCES airports(id),
    INDEX idx_flight_number (flight_number),
    INDEX idx_departure_date (scheduled_departure),
    INDEX idx_status (status)
);

-- Emergency contacts table
CREATE TABLE emergency_contacts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    contact_type VARCHAR(50) NOT NULL,
    phone_number VARCHAR(20) NOT NULL,
    department VARCHAR(100) NOT NULL,
    location VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE
);

-- Emergency incidents table
CREATE TABLE emergency_incidents (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    incident_type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    location VARCHAR(100),
    contact_phone VARCHAR(20),
    priority ENUM('Low', 'Medium', 'High', 'Critical') DEFAULT 'Medium',
    status ENUM('Open', 'In Progress', 'Resolved', 'Closed') DEFAULT 'Open',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Map terminals table
CREATE TABLE map_terminals (
    id INT AUTO_INCREMENT PRIMARY KEY,
    terminal_name VARCHAR(50) NOT NULL,
    terminal_code VARCHAR(5) NOT NULL UNIQUE,
    description TEXT
);

-- Map locations table
CREATE TABLE map_locations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    terminal_id INT,
    location_name VARCHAR(100) NOT NULL,
    location_type VARCHAR(50) NOT NULL,
    description TEXT,
    floor_level INT DEFAULT 0,
    coordinates_x DECIMAL(10,6),
    coordinates_y DECIMAL(10,6),
    is_active BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (terminal_id) REFERENCES map_terminals(id)
);

-- Chat sessions table
CREATE TABLE chat_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    session_id VARCHAR(36) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Chat messages table
CREATE TABLE chat_messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    session_id VARCHAR(36) NOT NULL,
    message_type ENUM('user', 'assistant') NOT NULL,
    message_text TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES chat_sessions(session_id)
);

-- Insert sample data
-- Default admin user (username: vikas, password: password)
INSERT INTO users (username, email, password_hash, full_name, phone) VALUES
('vikas', 'vikas@easyfly.com', 'pbkdf2:sha256:260000$P9mF4zGzqNBe5j5J$e85b72c36b9a0aabcbf62f6a32e85f1d42c82b1f7e3e6b0b8e0b1a3f4b9c8a2d', 'Vikas Kumar', '+91-9876543210'),
('admin', 'admin@easyfly.com', 'pbkdf2:sha256:260000$P9mF4zGzqNBe5j5J$e85b72c36b9a0aabcbf62f6a32e85f1d42c82b1f7e3e6b0b8e0b1a3f4b9c8a2d', 'Administrator', '+91-9876543211');

-- Airlines data
INSERT INTO airlines (airline_code, airline_name, country) VALUES
('AI', 'Air India', 'India'),
('6E', 'IndiGo', 'India'),
('UK', 'Vistara', 'India'),
('SG', 'SpiceJet', 'India'),
('EK', 'Emirates', 'UAE'),
('QR', 'Qatar Airways', 'Qatar'),
('SV', 'Saudia', 'Saudi Arabia'),
('9W', 'Jet Airways', 'India');

-- Airports data
INSERT INTO airports (airport_code, airport_name, city, country) VALUES
('CJB', 'Coimbatore International Airport', 'Coimbatore', 'India'),
('DEL', 'Indira Gandhi International Airport', 'Delhi', 'India'),
('BOM', 'Chhatrapati Shivaji International Airport', 'Mumbai', 'India'),
('MAA', 'Chennai International Airport', 'Chennai', 'India'),
('BLR', 'Kempegowda International Airport', 'Bangalore', 'India'),
('HYD', 'Rajiv Gandhi International Airport', 'Hyderabad', 'India'),
('CCU', 'Netaji Subhash Chandra Bose International Airport', 'Kolkata', 'India'),
('PNQ', 'Pune Airport', 'Pune', 'India'),
('AMD', 'Sardar Vallabhbhai Patel International Airport', 'Ahmedabad', 'India'),
('COK', 'Cochin International Airport', 'Kochi', 'India'),
('DXB', 'Dubai International Airport', 'Dubai', 'UAE'),
('DOH', 'Hamad International Airport', 'Doha', 'Qatar'),
('RUH', 'King Khalid International Airport', 'Riyadh', 'Saudi Arabia');

-- Get airport and airline IDs for flights
SET @cjb_id = (SELECT id FROM airports WHERE airport_code = 'CJB');
SET @del_id = (SELECT id FROM airports WHERE airport_code = 'DEL');
SET @bom_id = (SELECT id FROM airports WHERE airport_code = 'BOM');
SET @maa_id = (SELECT id FROM airports WHERE airport_code = 'MAA');
SET @blr_id = (SELECT id FROM airports WHERE airport_code = 'BLR');
SET @hyd_id = (SELECT id FROM airports WHERE airport_code = 'HYD');
SET @ccu_id = (SELECT id FROM airports WHERE airport_code = 'CCU');
SET @pnq_id = (SELECT id FROM airports WHERE airport_code = 'PNQ');
SET @amd_id = (SELECT id FROM airports WHERE airport_code = 'AMD');
SET @cok_id = (SELECT id FROM airports WHERE airport_code = 'COK');
SET @dxb_id = (SELECT id FROM airports WHERE airport_code = 'DXB');
SET @doh_id = (SELECT id FROM airports WHERE airport_code = 'DOH');
SET @ruh_id = (SELECT id FROM airports WHERE airport_code = 'RUH');

SET @ai_id = (SELECT id FROM airlines WHERE airline_code = 'AI');
SET @indigo_id = (SELECT id FROM airlines WHERE airline_code = '6E');
SET @vistara_id = (SELECT id FROM airlines WHERE airline_code = 'UK');
SET @spicejet_id = (SELECT id FROM airlines WHERE airline_code = 'SG');
SET @emirates_id = (SELECT id FROM airlines WHERE airline_code = 'EK');
SET @qatar_id = (SELECT id FROM airlines WHERE airline_code = 'QR');
SET @saudia_id = (SELECT id FROM airlines WHERE airline_code = 'SV');

-- Today's flights (ARRIVALS to Coimbatore)
INSERT INTO flights (flight_number, airline_id, departure_airport_id, arrival_airport_id, 
    scheduled_departure, scheduled_arrival, estimated_departure, estimated_arrival, 
    status, departure_terminal, arrival_terminal, departure_gate, arrival_gate, baggage_claim, aircraft_type) VALUES

-- Early Morning Arrivals (6-9 AM)
('AI 542', @ai_id, @del_id, @cjb_id, 
 DATE_ADD(CURDATE(), INTERVAL '04:30' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '06:30' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '04:35' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '06:35' HOUR_MINUTE),
 'On Time', '3', '1', 'D5', 'A1', 'Carousel 1', 'A320'),

('6E 431', @indigo_id, @maa_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '06:30' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '07:15' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '06:30' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '07:15' HOUR_MINUTE),
 'Arrived', '1', '1', 'C2', 'A2', 'Carousel 1', 'A320neo'),

('UK 623', @vistara_id, @blr_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '07:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '08:30' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '07:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '08:30' HOUR_MINUTE),
 'Arrived', '1', '1', 'B3', 'A3', 'Carousel 2', 'A321'),

('SG 234', @spicejet_id, @bom_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '08:00' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '09:50' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '08:15' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '10:05' HOUR_MINUTE),
 'Delayed', '2', '1', 'B7', 'A4', 'Carousel 1', 'B737'),

-- Morning Arrivals (9-12 PM)  
('AI 673', @ai_id, @hyd_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '09:00' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '10:45' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '09:00' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '10:45' HOUR_MINUTE),
 'On Time', '1', '1', 'A5', 'A5', 'Carousel 3', 'A320'),

('6E 287', @indigo_id, @ccu_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '09:15' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '11:30' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '09:15' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '11:30' HOUR_MINUTE),
 'Boarding', '2', '1', 'C4', 'A6', 'Carousel 2', 'A320neo'),

-- Afternoon Arrivals (12-6 PM)
('EK 568', @emirates_id, @dxb_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '10:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '12:20' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '10:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '12:20' HOUR_MINUTE),
 'On Time', '3', '2', 'A12', 'B1', 'International Carousel', 'B777'),

('UK 771', @vistara_id, @del_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '12:00' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '13:45' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '12:10' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '13:55' HOUR_MINUTE),
 'Delayed', '3', '1', 'D7', 'A7', 'Carousel 1', 'A321'),

('SG 178', @spicejet_id, @pnq_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '13:00' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '14:30' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '13:00' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '14:30' HOUR_MINUTE),
 'Scheduled', '1', '1', 'A8', 'A8', 'Carousel 3', 'B737'),

('QR 234', @qatar_id, @doh_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '13:15' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '15:45' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '13:15' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '15:45' HOUR_MINUTE),
 'Scheduled', '1', '2', 'A10', 'B2', 'International Carousel', 'A330'),

('6E 523', @indigo_id, @amd_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '14:50' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '16:20' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '14:50' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '16:20' HOUR_MINUTE),
 'Scheduled', '1', '1', 'B5', 'A9', 'Carousel 2', 'A320'),

('AI 891', @ai_id, @cok_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '16:30' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '17:15' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '16:30' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '17:15' HOUR_MINUTE),
 'Scheduled', '1', '1', 'A3', 'A10', 'Carousel 1', 'A320'),

-- Evening Arrivals (6-11 PM)
('SG 445', @spicejet_id, @maa_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '17:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '18:30' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '17:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '18:30' HOUR_MINUTE),
 'Scheduled', '1', '1', 'C3', 'A1', 'Carousel 2', 'B737'),

('UK 989', @vistara_id, @bom_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '18:00' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '19:45' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '18:00' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '19:45' HOUR_MINUTE),
 'Scheduled', '2', '1', 'B8', 'A2', 'Carousel 3', 'A321'),

('6E 667', @indigo_id, @blr_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '19:30' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '20:15' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '19:30' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '20:15' HOUR_MINUTE),
 'Scheduled', '1', '1', 'A6', 'A3', 'Carousel 1', 'A320neo'),

('EK 570', @emirates_id, @dxb_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '19:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '21:30' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '19:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '21:30' HOUR_MINUTE),
 'Scheduled', '3', '2', 'A11', 'B1', 'International Carousel', 'B777'),

('AI 334', @ai_id, @del_id, @cjb_id,
 DATE_ADD(CURDATE(), INTERVAL '21:00' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '22:45' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '21:00' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '22:45' HOUR_MINUTE),
 'Scheduled', '3', '1', 'D6', 'A4', 'Carousel 2', 'A320');

-- Today's flights (DEPARTURES from Coimbatore)
INSERT INTO flights (flight_number, airline_id, departure_airport_id, arrival_airport_id,
    scheduled_departure, scheduled_arrival, estimated_departure, estimated_arrival,
    status, departure_terminal, arrival_terminal, departure_gate, arrival_gate, aircraft_type) VALUES

-- Early Morning Departures (6-9 AM)
('AI 541', @ai_id, @cjb_id, @del_id,
 DATE_ADD(CURDATE(), INTERVAL '07:00' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '09:30' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '07:00' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '09:30' HOUR_MINUTE),
 'Departed', '1', '3', 'A1', 'D8', 'A320'),

('6E 432', @indigo_id, @cjb_id, @maa_id,
 DATE_ADD(CURDATE(), INTERVAL '08:15' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '09:00' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '08:15' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '09:00' HOUR_MINUTE),
 'Departed', '1', '1', 'A2', 'C5', 'A320neo'),

('UK 624', @vistara_id, @cjb_id, @blr_id,
 DATE_ADD(CURDATE(), INTERVAL '09:30' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '10:15' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '09:30' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '10:15' HOUR_MINUTE),
 'Departed', '1', '1', 'A3', 'B4', 'A321'),

-- Morning Departures (9-12 PM)
('SG 235', @spicejet_id, @cjb_id, @bom_id,
 DATE_ADD(CURDATE(), INTERVAL '10:50' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '12:45' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '11:05' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '13:00' HOUR_MINUTE),
 'Delayed', '1', '2', 'A4', 'B9', 'B737'),

('AI 674', @ai_id, @cjb_id, @hyd_id,
 DATE_ADD(CURDATE(), INTERVAL '11:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '13:30' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '11:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '13:30' HOUR_MINUTE),
 'Boarding', '1', '1', 'A5', 'A7', 'A320'),

-- Afternoon Departures (12-6 PM)
('EK 569', @emirates_id, @cjb_id, @dxb_id,
 DATE_ADD(CURDATE(), INTERVAL '13:20' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '16:45' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '13:20' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '16:45' HOUR_MINUTE),
 'Boarding', '2', '3', 'B1', 'A13', 'B777'),

('6E 288', @indigo_id, @cjb_id, @ccu_id,
 DATE_ADD(CURDATE(), INTERVAL '14:30' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '16:45' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '14:30' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '16:45' HOUR_MINUTE),
 'Scheduled', '1', '2', 'A6', 'C6', 'A320neo'),

('UK 772', @vistara_id, @cjb_id, @del_id,
 DATE_ADD(CURDATE(), INTERVAL '15:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '18:15' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '15:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '18:15' HOUR_MINUTE),
 'Scheduled', '1', '3', 'A7', 'D9', 'A321'),

('QR 235', @qatar_id, @cjb_id, @doh_id,
 DATE_ADD(CURDATE(), INTERVAL '16:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '18:15' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '16:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '18:15' HOUR_MINUTE),
 'Scheduled', '2', '1', 'B2', 'A14', 'A330'),

('SG 179', @spicejet_id, @cjb_id, @pnq_id,
 DATE_ADD(CURDATE(), INTERVAL '17:30' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '19:00' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '17:30' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '19:00' HOUR_MINUTE),
 'Scheduled', '1', '1', 'A8', 'A9', 'B737'),

-- Evening Departures (6-11 PM)
('6E 524', @indigo_id, @cjb_id, @amd_id,
 DATE_ADD(CURDATE(), INTERVAL '18:20' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '19:50' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '18:20' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '19:50' HOUR_MINUTE),
 'Scheduled', '1', '1', 'A9', 'B6', 'A320'),

('AI 892', @ai_id, @cjb_id, @cok_id,
 DATE_ADD(CURDATE(), INTERVAL '19:15' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '20:00' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '19:15' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '20:00' HOUR_MINUTE),
 'Scheduled', '1', '1', 'A10', 'A4', 'A320'),

('SG 446', @spicejet_id, @cjb_id, @maa_id,
 DATE_ADD(CURDATE(), INTERVAL '20:30' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '21:15' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '20:30' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '21:15' HOUR_MINUTE),
 'Scheduled', '1', '1', 'A1', 'C4', 'B737'),

('UK 990', @vistara_id, @cjb_id, @bom_id,
 DATE_ADD(CURDATE(), INTERVAL '21:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '23:30' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '21:45' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '23:30' HOUR_MINUTE),
 'Scheduled', '1', '2', 'A2', 'B10', 'A321'),

('6E 668', @indigo_id, @cjb_id, @blr_id,
 DATE_ADD(CURDATE(), INTERVAL '22:15' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '23:00' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '22:15' HOUR_MINUTE), DATE_ADD(CURDATE(), INTERVAL '23:00' HOUR_MINUTE),
 'Scheduled', '1', '1', 'A3', 'A7', 'A320neo'),

('EK 571', @emirates_id, @cjb_id, @dxb_id,
 DATE_ADD(CURDATE(), INTERVAL '23:30' HOUR_MINUTE), DATE_ADD(DATE_ADD(CURDATE(), INTERVAL 1 DAY), INTERVAL '03:00' HOUR_MINUTE),
 DATE_ADD(CURDATE(), INTERVAL '23:30' HOUR_MINUTE), DATE_ADD(DATE_ADD(CURDATE(), INTERVAL 1 DAY), INTERVAL '03:00' HOUR_MINUTE),
 'Scheduled', '2', '3', 'B1', 'A15', 'B777');

-- Emergency contacts
INSERT INTO emergency_contacts (contact_type, phone_number, department, location) VALUES
('security', '+91-422-2560551', 'Airport Security', 'Security Control Room'),
('medical', '+91-422-2560552', 'Medical Emergency', 'Medical Center'),
('fire', '+91-422-2560553', 'Fire Department', 'Fire Station'),
('police', '100', 'Police', 'Police Station'),
('ambulance', '108', 'Ambulance Service', 'Medical Center');

-- Map terminals
INSERT INTO map_terminals (terminal_name, terminal_code, description) VALUES
('Terminal 1', 'T1', 'Domestic Terminal'),
('Terminal 2', 'T2', 'International Terminal');

-- Map locations
SET @t1_id = (SELECT id FROM map_terminals WHERE terminal_code = 'T1');
SET @t2_id = (SELECT id FROM map_terminals WHERE terminal_code = 'T2');

INSERT INTO map_locations (terminal_id, location_name, location_type, description, floor_level) VALUES
(@t1_id, 'Check-in Counters 1-10', 'check-in', 'Domestic check-in counters', 0),
(@t1_id, 'Check-in Counters 11-20', 'check-in', 'Domestic check-in counters', 0),
(@t1_id, 'Security Checkpoint A', 'security', 'Main security checkpoint', 0),
(@t1_id, 'Food Court', 'food', 'Main food court with multiple restaurants', 1),
(@t1_id, 'Gates A1-A10', 'gate', 'Domestic departure gates', 1),
(@t1_id, 'Baggage Claim Carousel 1', 'baggage', 'Domestic baggage claim', 0),
(@t1_id, 'Baggage Claim Carousel 2', 'baggage', 'Domestic baggage claim', 0),
(@t1_id, 'Baggage Claim Carousel 3', 'baggage', 'Domestic baggage claim', 0),
(@t2_id, 'International Check-in', 'check-in', 'International check-in counters', 0),
(@t2_id, 'Security Checkpoint B', 'security', 'International security checkpoint', 0),
(@t2_id, 'Gates B1-B5', 'gate', 'International departure gates', 1),
(@t2_id, 'International Baggage Claim', 'baggage', 'International baggage claim area', 0),
(@t2_id, 'Duty Free Shop', 'shopping', 'International duty free shopping', 1),
(@t2_id, 'Business Lounge', 'lounge', 'Premium passenger lounge', 1);

-- Set completion message
SELECT 'Easy Fly Database initialized successfully!' as 'Status';
SELECT COUNT(*) as 'Total Flights' FROM flights;
SELECT COUNT(*) as 'Total Airlines' FROM airlines;
SELECT COUNT(*) as 'Total Airports' FROM airports;
