-- Local development only. All demo accounts use the password Sid@123456789.
-- Run after initializing the schema with `flask --app backend.api init-db`.
INSERT INTO users (name, email, password_hash, role_name, approved, active)
VALUES
    (
        'Asha Customer',
        'customer@example.com',
        'scrypt:32768:8:1$O1ccWzcmaieBxF0C$d153aefdda8fe9485aa8c304f1e2915627a64f3791e665c5f38b62d27b78f4b5c64b97eb7ce9f8645b0a660b9b8915b2bdb53c11a0d488b2e915cfe1a8a172f1',
        'customer',
        TRUE,
        TRUE
    ),
    (
        'Ravi Seller',
        'seller@example.com',
        'scrypt:32768:8:1$O1ccWzcmaieBxF0C$d153aefdda8fe9485aa8c304f1e2915627a64f3791e665c5f38b62d27b78f4b5c64b97eb7ce9f8645b0a660b9b8915b2bdb53c11a0d488b2e915cfe1a8a172f1',
        'seller',
        TRUE,
        TRUE
    ),
    (
        'Meera Pending Seller',
        'pending-seller@example.com',
        'scrypt:32768:8:1$O1ccWzcmaieBxF0C$d153aefdda8fe9485aa8c304f1e2915627a64f3791e665c5f38b62d27b78f4b5c64b97eb7ce9f8645b0a660b9b8915b2bdb53c11a0d488b2e915cfe1a8a172f1',
        'seller',
        FALSE,
        TRUE
    ),
    (
        'Sam Inactive Customer',
        'inactive@example.com',
        'scrypt:32768:8:1$O1ccWzcmaieBxF0C$d153aefdda8fe9485aa8c304f1e2915627a64f3791e665c5f38b62d27b78f4b5c64b97eb7ce9f8645b0a660b9b8915b2bdb53c11a0d488b2e915cfe1a8a172f1',
        'customer',
        TRUE,
        FALSE
    )
AS demo_user
ON DUPLICATE KEY UPDATE
    name = demo_user.name,
    password_hash = demo_user.password_hash,
    role_name = demo_user.role_name,
    approved = demo_user.approved,
    active = demo_user.active;
