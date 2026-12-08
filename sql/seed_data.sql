
USE careit_support;

-- Supported applications
INSERT INTO applications (name, description)
VALUES
    ('Epic EMR', 'Electronic medical record system'),
    ('Microsoft 365', 'Productivity and communication tools'),
    ('Patient Portal', 'Patient-facing healthcare application'),
    ('Laboratory Information System', 'Laboratory operations and specimen tracking'),
    ('Network Services', 'Network connectivity and infrastructure');

-- Hospital departments
INSERT INTO departments (name)
VALUES
    ('Laboratory'),
    ('Nursing'),
    ('Radiology'),
    ('Administration'),
    ('Patient Services'),
    ('Phlebotomy'),
    ('Pharmacy'),
    ('Emergency Department');
