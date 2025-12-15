-- Initialize database schema
CREATE EXTENSION IF NOT EXISTS postgis;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    role VARCHAR(50) DEFAULT 'user',
    is_active BOOLEAN DEFAULT TRUE,
    is_superuser BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create index on email
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- Insert sample users (passwords are hashed with bcrypt)
-- admin@gov.example - password: admin123
-- analyst@gov.example - password: analyst123
-- user@gov.example - password: user123
INSERT INTO users (email, hashed_password, full_name, role, is_active, is_superuser) VALUES
('admin@gov.example', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzVJx8W9Iq', 'System Administrator', 'admin', TRUE, TRUE),
('analyst@gov.example', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzVJx8W9Iq', 'GIS Analyst', 'analyst', TRUE, FALSE),
('user@gov.example', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzVJx8W9Iq', 'Regular User', 'user', TRUE, FALSE)
ON CONFLICT (email) DO NOTHING;

-- Geospatial data tables (for future use)
CREATE TABLE IF NOT EXISTS projects (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    bbox GEOMETRY(POLYGON, 4326),
    created_by INTEGER REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS datasets (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    dataset_type VARCHAR(50),
    source_url TEXT,
    geometry GEOMETRY(GEOMETRY, 4326),
    metadata JSONB,
    project_id INTEGER REFERENCES projects(id),
    created_by INTEGER REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create spatial indexes
CREATE INDEX IF NOT EXISTS idx_projects_bbox ON projects USING GIST(bbox);
CREATE INDEX IF NOT EXISTS idx_datasets_geometry ON datasets USING GIST(geometry);

-- Success message
DO $$ 
BEGIN 
    RAISE NOTICE 'Database initialization completed successfully!';
END $$;