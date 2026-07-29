-- 1. Buat tabel arus kas
CREATE TABLE arus_kas (
    id SERIAL PRIMARY KEY,
    tanggal DATE NOT NULL,
    tipe VARCHAR(50) NOT NULL,
    kategori VARCHAR(100) NOT NULL,
    nominal NUMERIC NOT NULL,
    keterangan TEXT
);

-- 2. Aktifkan pgcrypto untuk password hashing
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- 3. Buat tabel pengguna dengan role
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role VARCHAR(20) DEFAULT 'staff'
);

-- 4. Buat akun Admin dan Staff/Kasir
-- Password admin: admin123
INSERT INTO users (username, password_hash, role) 
VALUES ('admin', crypt('admin123', gen_salt('bf')), 'admin');

-- Password kasir: kasir123
INSERT INTO users (username, password_hash, role) 
VALUES ('kasir1', crypt('kasir123', gen_salt('bf')), 'staff');