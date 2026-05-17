-- Easy Fly Airport Management System Database Schema
-- Created for login, flight status, emergency, AI chatbot, and map functionality

-- Create database
CREATE DATABASE IF NOT EXISTS easy_fly_db;
USE easy_fly_db;

-- Users table for authentication
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    last_login TIMESTAMP NULL
);

-- Airlines table
CREATE TABLE airlines (
    id INT PRIMARY KEY AUTO_INCREMENT,
    airline_code VARCHAR(3) UNIQUE NOT NULL,
    airline_name VARCHAR(100) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE
);

-- Airports table
CREATE TABLE airports (
    id INT PRIMARY KEY AUTO_INCREMENT,
    airport_code VARCHAR(3) UNIQUE NOT NULL,
    airport_name VARCHAR(100) NOT NULL,
    city VARCHAR(50) NOT NULL,
    country VARCHAR(50) NOT NULL,
    timezone VARCHAR(50) DEFAULT 'Asia/Kolkata'
);

-- Flights table for flight status tracking
CREATE TABLE flights (
    id INT PRIMARY KEY AUTO_INCREMENT,
    flight_number VARCHAR(10) NOT NULL,
    airline_id INT,
    departure_airport_id INT,
    arrival_airport_id INT,
    scheduled_departure DATETIME NOT NULL,
    scheduled_arrival DATETIME NOT NULL,
    estimated_departure DATETIME,
    estimated_arrival DATETIME,
    actual_departure DATETIME NULL,
    actual_arrival DATETIME NULL,
    departure_terminal VARCHAR(5),
    departure_gate VARCHAR(10),
    arrival_terminal VARCHAR(5),
    baggage_claim VARCHAR(20),
    status ENUM('Scheduled', 'On Time', 'Delayed', 'Boarding', 'Departed', 'Arrived', 'Cancelled') DEFAULT 'Scheduled',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (airline_id) REFERENCES airlines(id),
    FOREIGN KEY (departure_airport_id) REFERENCES airports(id),
    FOREIGN KEY (arrival_airport_id) REFERENCES airports(id),
    INDEX idx_flight_number_date (flight_number, scheduled_departure),
    INDEX idx_departure_date (scheduled_departure),
    INDEX idx_status (status)
);

-- Emergency contacts and incidents
CREATE TABLE emergency_contacts (
    id INT PRIMARY KEY AUTO_INCREMENT,
    contact_type ENUM('Medical', 'Security', 'Lost_Found', 'General') NOT NULL,
    phone_number VARCHAR(20) NOT NULL,
    department VARCHAR(100) NOT NULL,
    location VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE
);

-- Emergency incidents logging
CREATE TABLE emergency_incidents (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NULL,
    incident_type ENUM('Medical', 'Security', 'Lost_Item', 'General') NOT NULL,
    description TEXT,
    location VARCHAR(100),
    contact_phone VARCHAR(20),
    status ENUM('Open', 'In_Progress', 'Resolved', 'Closed') DEFAULT 'Open',
    priority ENUM('Low', 'Medium', 'High', 'Critical') DEFAULT 'Medium',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- AI Chatbot conversations
CREATE TABLE chat_sessions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NULL,
    session_id VARCHAR(100) UNIQUE NOT NULL,
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP NULL,
    is_active BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Chat messages
CREATE TABLE chat_messages (
    id INT PRIMARY KEY AUTO_INCREMENT,
    session_id VARCHAR(100) NOT NULL,
    message_type ENUM('user', 'assistant') NOT NULL,
    message_text TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSON NULL,
    FOREIGN KEY (session_id) REFERENCES chat_sessions(session_id)
);

-- Airport map locations
CREATE TABLE map_terminals (
    id INT PRIMARY KEY AUTO_INCREMENT,
    terminal_name VARCHAR(50) NOT NULL,
    terminal_code VARCHAR(5) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE
);

-- Map locations/points of interest
CREATE TABLE map_locations (
    id INT PRIMARY KEY AUTO_INCREMENT,
    terminal_id INT,
    location_name VARCHAR(100) NOT NULL,
    location_type ENUM('Gate', 'Check_In', 'Security', 'Shop', 'Restaurant', 'Lounge', 'Restroom', 'Baggage_Claim', 'Transport', 'Service', 'Emergency') NOT NULL,
    floor_level INT DEFAULT 0,
    coordinates_x DECIMAL(10,6),
    coordinates_y DECIMAL(10,6),
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    opening_hours VARCHAR(50),
    contact_info VARCHAR(100),
    FOREIGN KEY (terminal_id) REFERENCES map_terminals(id),
    INDEX idx_location_type (location_type),
    INDEX idx_terminal_floor (terminal_id, floor_level)
);

-- User sessions for maintaining login state
CREATE TABLE user_sessions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    session_token VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Insert sample data

-- Airlines
INSERT INTO airlines (airline_code, airline_name) VALUES 
('AI', 'Air India'),
('6E', 'IndiGo'),
('SG', 'SpiceJet'),
('UK', 'Vistara'),
('G8', 'Go First');

-- Airports
INSERT INTO airports (airport_code, airport_name, city, country) VALUES 
('CJB', 'Coimbatore International Airport', 'Coimbatore', 'India'),
('DEL', 'Indira Gandhi International Airport', 'Delhi', 'India'),
('BOM', 'Chhatrapati Shivaji International Airport', 'Mumbai', 'India'),
('BLR', 'Kempegowda International Airport', 'Bangalore', 'India'),
('MAA', 'Chennai International Airport', 'Chennai', 'India');

-- Terminals
INSERT INTO map_terminals (terminal_name, terminal_code) VALUES 
('Terminal 1', 'T1'),
('Terminal 2', 'T2'),
('Terminal 3', 'T3');

-- Sample flights
INSERT INTO flights (flight_number, airline_id, departure_airport_id, arrival_airport_id, 
                   scheduled_departure, scheduled_arrival, estimated_departure, estimated_arrival,
                   departure_terminal, departure_gate, arrival_terminal, baggage_claim, status) VALUES 
('AI123', 1, 1, 2, '2025-09-04 10:00:00', '2025-09-04 12:30:00', '2025-09-04 10:00:00', '2025-09-04 12:30:00', '1', 'A12', '3', 'Carousel 5', 'On Time'),
('6E456', 2, 1, 3, '2025-09-04 13:15:00', '2025-09-04 15:00:00', '2025-09-04 13:45:00', '2025-09-04 15:30:00', '1', 'B07', '2', 'Carousel 2', 'Delayed'),
('SG789', 3, 1, 4, '2025-09-04 16:30:00', '2025-09-04 18:45:00', '2025-09-04 16:30:00', '2025-09-04 18:45:00', '2', 'C03', '1', 'Carousel 1', 'On Time');

-- Emergency contacts
INSERT INTO emergency_contacts (contact_type, phone_number, department, location) VALUES 
('Security', '044-2256-0551', 'Airport Security', 'Terminal 1, 2, 3'),
('Medical', '044-2256-0552', 'Medical Services', 'Terminal 1 - Ground Floor'),
('Lost_Found', '044-2256-0554', 'Lost & Found', 'Arrivals Hall'),
('General', '044-2256-0555', 'General Information', 'Information Desk');

-- Sample map locations
INSERT INTO map_locations (terminal_id, location_name, location_type, floor_level, coordinates_x, coordinates_y, description, opening_hours, contact_info) VALUES 
(1, 'Gate A12', 'Gate', 1, 11.0168, 76.9558, 'International Departure Gate A12', '24/7', 'Check with airline staff'),
(1, 'Security Check Point 1', 'Security', 0, 11.0165, 76.9555, 'Main security checkpoint for Terminal 1', '24/7', '044-2256-0551'),
(1, 'Check-in Counter 1-10', 'Check_In', 0, 11.0162, 76.9552, 'Air India and IndiGo check-in counters', '04:00-22:00', 'Check airline timings'),
(1, 'Food Court', 'Restaurant', 1, 11.0170, 76.9560, 'Main food court with multiple dining options', '06:00-23:00', 'Various vendors'),
(2, 'Gate B07', 'Gate', 0, 11.0172, 76.9565, 'Domestic Departure Gate B07', '24/7', 'Check with airline staff'),
(2, 'Baggage Claim Carousel 2', 'Baggage_Claim', 0, 11.0158, 76.9548, 'Baggage claim for domestic arrivals', '24/7', 'Baggage services'),
(3, 'VIP Lounge', 'Lounge', 1, 11.0175, 76.9570, 'Premium passenger lounge', '05:00-01:00', '044-2256-0560');
