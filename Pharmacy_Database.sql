-- =====================================================================
-- Pharmacy Inventory and Sales Management System
-- CS 211 (Information Management) / CS 214 (Web Programming)
-- Database: pharmacy_management_db  (5 tables, 12 rows each)
-- =====================================================================

DROP DATABASE IF EXISTS pharmacy_management_db;
CREATE DATABASE pharmacy_management_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE pharmacy_management_db;

-- ---------------------------------------------------------------------
-- 1. suppliers
-- ---------------------------------------------------------------------
CREATE TABLE suppliers (
    supplier_id    INT AUTO_INCREMENT PRIMARY KEY,
    supplier_name  VARCHAR(100) NOT NULL,
    contact_person VARCHAR(80)  NOT NULL,
    email          VARCHAR(100) NOT NULL UNIQUE,
    phone_number   VARCHAR(20)  NOT NULL,
    address        VARCHAR(150) NOT NULL,
    city           VARCHAR(60)  NOT NULL,
    country        VARCHAR(60)  NOT NULL DEFAULT 'Philippines',
    payment_terms  ENUM('COD','Net 15','Net 30','Net 45','Net 60') NOT NULL DEFAULT 'Net 30',
    status         ENUM('Active','Inactive','On Hold') NOT NULL DEFAULT 'Active',
    created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 2. medicines
-- ---------------------------------------------------------------------
CREATE TABLE medicines (
    medicine_id           INT AUTO_INCREMENT PRIMARY KEY,
    supplier_id           INT NOT NULL,
    medicine_name         VARCHAR(100) NOT NULL,
    generic_name          VARCHAR(120) NOT NULL,
    category              VARCHAR(60)  NOT NULL,
    dosage_form           ENUM('Tablet','Capsule','Syrup','Inhaler','Spray','Solution','Cream','Injection') NOT NULL,
    unit_price            DECIMAL(10,2) NOT NULL,
    stock_quantity        INT NOT NULL DEFAULT 0,
    reorder_level         INT NOT NULL DEFAULT 20,
    expiration_date       DATE NOT NULL,
    batch_number          VARCHAR(30) NOT NULL,
    requires_prescription TINYINT(1) NOT NULL DEFAULT 0,
    CONSTRAINT fk_medicines_supplier FOREIGN KEY (supplier_id)
        REFERENCES suppliers (supplier_id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 3. customers
-- ---------------------------------------------------------------------
CREATE TABLE customers (
    customer_id       INT AUTO_INCREMENT PRIMARY KEY,
    first_name        VARCHAR(60) NOT NULL,
    last_name         VARCHAR(60) NOT NULL,
    date_of_birth     DATE NOT NULL,
    gender            ENUM('Male','Female','Other') NOT NULL,
    phone_number      VARCHAR(20) NOT NULL,
    email             VARCHAR(100) NULL,
    address           VARCHAR(150) NOT NULL,
    loyalty_points    INT NOT NULL DEFAULT 0,
    senior_citizen_id VARCHAR(30) NULL,
    registered_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 4. employees
-- ---------------------------------------------------------------------
CREATE TABLE employees (
    employee_id       INT AUTO_INCREMENT PRIMARY KEY,
    first_name        VARCHAR(60) NOT NULL,
    last_name         VARCHAR(60) NOT NULL,
    role              ENUM('Pharmacist','Cashier','Pharmacy Assistant','Inventory Clerk','Manager') NOT NULL,
    license_number    VARCHAR(30) NULL,
    email             VARCHAR(100) NOT NULL UNIQUE,
    phone_number      VARCHAR(20) NOT NULL,
    hire_date         DATE NOT NULL,
    salary            DECIMAL(10,2) NOT NULL,
    employment_status ENUM('Active','On Leave','Resigned','Terminated') NOT NULL DEFAULT 'Active'
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 5. sales_transactions  (customer_id is NULL for walk-in customers)
-- ---------------------------------------------------------------------
CREATE TABLE sales_transactions (
    sale_id            INT AUTO_INCREMENT PRIMARY KEY,
    customer_id        INT NULL,
    employee_id        INT NOT NULL,
    medicine_id        INT NOT NULL,
    quantity_sold      INT NOT NULL,
    unit_price_at_sale DECIMAL(10,2) NOT NULL,
    discount_amount    DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    total_amount       DECIMAL(10,2) NOT NULL,
    payment_method     ENUM('Cash','GCash','Maya','Credit Card','Debit Card') NOT NULL,
    prescription_number VARCHAR(30) NULL,
    sale_date          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_sales_customer FOREIGN KEY (customer_id)
        REFERENCES customers (customer_id) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT fk_sales_employee FOREIGN KEY (employee_id)
        REFERENCES employees (employee_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_sales_medicine FOREIGN KEY (medicine_id)
        REFERENCES medicines (medicine_id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- =====================================================================
-- SAMPLE DATA (12 rows per table)
-- =====================================================================

INSERT INTO suppliers (supplier_name, contact_person, email, phone_number, address, city, country, payment_terms, status) VALUES
('Luzon MediSupply Corp.',       'Ana Villareal',   'ana@luzonmedisupply.example.ph',   '(02) 8123-4501', '123 Shaw Boulevard',            'Mandaluyong City', 'Philippines', 'Net 30', 'Active'),
('Visayas Pharma Trading',       'Carlos Ledesma',  'carlos@visayaspharma.example.ph',  '(032) 255-3102', '48 Osmena Boulevard',           'Cebu City',        'Philippines', 'Net 45', 'Active'),
('Mindanao Health Distributors', 'Nora Abellana',   'nora@mindanaohealth.example.ph',   '(082) 227-7810', '9 J.P. Laurel Avenue',          'Davao City',       'Philippines', 'Net 30', 'Active'),
('Bicol Pharma Wholesale',       'Ramil Estrada',   'ramil@bicolpharma.example.ph',     '(054) 473-2216', '27 Panganiban Drive',           'Naga City',        'Philippines', 'Net 15', 'Active'),
('Pacific Drug Merchants',       'Liza Magno',      'liza@pacificdrug.example.ph',      '(02) 8845-9023', '210 Ayala Avenue',              'Makati City',      'Philippines', 'Net 60', 'Active'),
('Cordillera Wellness Supply',   'Peter Dumlao',    'peter@cordilleraws.example.ph',    '(074) 442-6618', '15 Session Road',               'Baguio City',      'Philippines', 'Net 30', 'Active'),
('Iloilo MedSource Inc.',        'Joy Tupas',       'joy@iloilomedsource.example.ph',   '(033) 337-4125', '62 Iznart Street',              'Iloilo City',      'Philippines', 'Net 45', 'Active'),
('Metro Antiseptic & Care Co.',  'Henry Uy',        'henry@metroantiseptic.example.ph', '(02) 8926-3340', '78 Timog Avenue',               'Quezon City',      'Philippines', 'COD',    'Active'),
('Southern Tagalog Pharma',      'Marissa Dizon',   'marissa@stpharma.example.ph',      '(043) 723-5509', '33 C.M. Recto Avenue',          'Lipa City',        'Philippines', 'Net 30', 'On Hold'),
('Pampanga Generics Corp.',      'Noel Manalo',     'noel@pampangagenerics.example.ph', '(045) 961-2874', '5 McArthur Highway',            'San Fernando',     'Philippines', 'Net 15', 'Active'),
('Cagayan Valley Drug Center',   'Alma Rivera',     'alma@cvdrugcenter.example.ph',     '(078) 844-1197', '41 Rizal Street',               'Tuguegarao City',  'Philippines', 'Net 30', 'Active'),
('Zamboanga MedTrade',           'Farouk Hassan',   'farouk@zamboangamed.example.ph',   '(062) 991-6032', '19 Valderrosa Street',          'Zamboanga City',   'Philippines', 'Net 45', 'Inactive');

INSERT INTO medicines (supplier_id, medicine_name, generic_name, category, dosage_form, unit_price, stock_quantity, reorder_level, expiration_date, batch_number, requires_prescription) VALUES
(1, 'Biogesic 500mg',        'Paracetamol 500mg',                  'Analgesic',        'Tablet',   5.50, 500, 100, '2027-08-31', 'BIO-2401', 0),
(2, 'Amoxil 500mg',          'Amoxicillin 500mg',                  'Antibiotic',       'Capsule', 18.00,  58, 100, '2027-03-15', 'AMX-2312', 1),
(1, 'Neozep Forte',          'Phenylephrine/Chlorphenamine/Paracetamol', 'Cold and Flu', 'Tablet',  7.25, 292,  80, '2027-05-20', 'NEO-2405', 0),
(3, 'Losartan 50mg',         'Losartan Potassium 50mg',            'Antihypertensive', 'Tablet',  12.00,  10,  60, '2027-01-31', 'LOS-2310', 1),
(3, 'Glucophage 500mg',      'Metformin HCl 500mg',                'Antidiabetic',     'Tablet',   6.75, 190, 100, '2027-09-30', 'GLU-2408', 1),
(4, 'Ventolin 100mcg',       'Salbutamol 100mcg',                  'Bronchodilator',   'Inhaler', 385.00,  24,  20, '2027-06-30', 'VEN-2402', 1),
(5, 'Allerta 10mg',          'Cetirizine 10mg',                    'Antihistamine',    'Tablet',   8.50,  15,  50, '2027-02-28', 'ALL-2311', 0),
(5, 'Salinase Nasal Spray',  'Sodium Chloride 0.65%',              'Decongestant',     'Spray',  145.00,  58,  30, '2027-10-15', 'SAL-2406', 0),
(6, 'Ascorbic Acid 500mg',   'Vitamin C 500mg',                    'Supplement',       'Tablet',   4.50, 570, 150, '2028-01-31', 'VTC-2501', 0),
(7, 'Losec 20mg',            'Omeprazole 20mg',                    'Antacid',          'Capsule', 14.50, 106,  50, '2027-07-31', 'OME-2404', 1),
(8, 'Betadine Solution 60ml','Povidone-Iodine 10%',                'Antiseptic',       'Solution',98.00,  33,  20, '2028-03-31', 'BET-2502', 0),
(2, 'Ponstan 500mg',         'Mefenamic Acid 500mg',               'Analgesic',        'Capsule',  9.00,  50,  80, '2027-04-30', 'PON-2403', 1);

INSERT INTO customers (first_name, last_name, date_of_birth, gender, phone_number, email, address, loyalty_points, senior_citizen_id) VALUES
('Maria Clara',  'Santos',     '1990-05-14', 'Female', '0917-123-4501', 'maria.santos@example.com',    '12 Magsaysay Avenue, Naga City',               120, NULL),
('Juan',         'Dela Cruz',  '1985-11-02', 'Male',   '0918-234-5602', 'juan.delacruz@example.com',   '45 Panganiban Drive, Naga City',                80, NULL),
('Rosario',      'Villanueva', '1958-03-21', 'Female', '0919-345-6703', 'rosario.v@example.com',       '88 Penafrancia Avenue, Naga City',             300, 'SC-2024-0031'),
('Antonio',      'Reyes',      '1955-07-09', 'Male',   '0920-456-7804', NULL,                          '5 Elias Angeles Street, Naga City',            450, 'SC-2024-0042'),
('Lourdes',      'Garcia',     '1978-01-30', 'Female', '0921-567-8905', 'lourdes.garcia@example.com',  '23 Barlin Street, Naga City',                   60, NULL),
('Ramon',        'Bautista',   '1992-09-18', 'Male',   '0922-678-9006', 'ramon.bautista@example.com',  '17 Abella Street, Camaligan, Camarines Sur',    25, NULL),
('Catherine',    'Mendoza',    '2000-12-05', 'Female', '0923-789-0107', 'cath.mendoza@example.com',    '9 Concepcion Pequena, Naga City',               10, NULL),
('Eduardo',      'Aquino',     '1980-04-27', 'Male',   '0924-890-1208', NULL,                          '31 Roxas Avenue, Legazpi City, Albay',          40, NULL),
('Remedios',     'Castillo',   '1952-06-12', 'Female', '0925-901-2309', 'remedios.c@example.com',      '64 Dimasalang Street, Naga City',              210, 'SC-2023-0117'),
('Jericho',      'Navarro',    '1996-02-23', 'Male',   '0926-012-3410', 'jericho.navarro@example.com', '102 Tabuco Road, Naga City',                    35, NULL),
('Teresita',     'Ocampo',     '1960-10-08', 'Female', '0927-123-4511', NULL,                          '7 Mabolo Road, Naga City',                     175, 'SC-2024-0088'),
('Mark Anthony', 'Lim',        '1988-08-16', 'Male',   '0928-234-5612', 'markanthony.lim@example.com', '50 Del Rosario Street, Pili, Camarines Sur',    90, NULL);

INSERT INTO employees (first_name, last_name, role, license_number, email, phone_number, hire_date, salary, employment_status) VALUES
('Angelica', 'Ramos',     'Pharmacist',         'PRC-0123456', 'angelica.ramos@pharmacy.example.ph',   '0917-555-0101', '2019-06-03', 38000.00, 'Active'),
('Mario',    'Delgado',   'Cashier',            NULL,          'mario.delgado@pharmacy.example.ph',    '0917-555-0102', '2021-02-15', 18500.00, 'Active'),
('Patricia', 'Lopez',     'Pharmacist',         'PRC-0234567', 'patricia.lopez@pharmacy.example.ph',   '0917-555-0103', '2020-08-10', 36500.00, 'Active'),
('Joseph',   'Tan',       'Manager',            'PRC-0345678', 'joseph.tan@pharmacy.example.ph',       '0917-555-0104', '2017-01-09', 55000.00, 'Active'),
('Grace',    'Alcantara', 'Pharmacy Assistant', NULL,          'grace.alcantara@pharmacy.example.ph',  '0917-555-0105', '2022-05-23', 17000.00, 'Active'),
('Dennis',   'Flores',    'Inventory Clerk',    NULL,          'dennis.flores@pharmacy.example.ph',    '0917-555-0106', '2021-11-08', 19000.00, 'Active'),
('Cynthia',  'Morales',   'Cashier',            NULL,          'cynthia.morales@pharmacy.example.ph',  '0917-555-0107', '2023-03-06', 18000.00, 'Active'),
('Raul',     'Pascual',   'Pharmacist',         'PRC-0456789', 'raul.pascual@pharmacy.example.ph',     '0917-555-0108', '2018-09-17', 40000.00, 'On Leave'),
('Belinda',  'Cruz',      'Pharmacy Assistant', NULL,          'belinda.cruz@pharmacy.example.ph',     '0917-555-0109', '2023-07-24', 16500.00, 'Active'),
('Francis',  'Gomez',     'Cashier',            NULL,          'francis.gomez@pharmacy.example.ph',    '0917-555-0110', '2024-01-15', 17500.00, 'Active'),
('Isabel',   'Navarro',   'Pharmacist',         'PRC-0567890', 'isabel.navarro@pharmacy.example.ph',   '0917-555-0111', '2022-10-03', 37000.00, 'Active'),
('Victor',   'Santiago',  'Inventory Clerk',    NULL,          'victor.santiago@pharmacy.example.ph',  '0917-555-0112', '2020-04-20', 19500.00, 'Resigned');

-- total_amount = (quantity_sold * unit_price_at_sale) - discount_amount
-- Senior citizen purchases carry the 20% discount.
INSERT INTO sales_transactions (customer_id, employee_id, medicine_id, quantity_sold, unit_price_at_sale, discount_amount, total_amount, payment_method, prescription_number, sale_date) VALUES
(1,    2,  1, 10,   5.50,  0.00,  55.00, 'Cash',        NULL,            '2026-12-01 09:15:00'),
(2,    1,  2, 21,  18.00,  0.00, 378.00, 'Cash',        'RX-2026-0001',  '2026-12-02 10:40:00'),
(3,    7,  3,  8,   7.25, 11.60,  46.40, 'Cash',        NULL,            '2026-12-03 11:05:00'),
(4,    3,  4, 30,  12.00, 72.00, 288.00, 'GCash',       'RX-2026-0002',  '2026-12-04 14:20:00'),
(5,    1,  5, 60,   6.75,  0.00, 405.00, 'Cash',        'RX-2026-0003',  '2026-12-05 16:00:00'),
(6,   11,  6,  1, 385.00,  0.00, 385.00, 'Credit Card', 'RX-2026-0004',  '2026-12-07 09:50:00'),
(7,   10,  7, 10,   8.50,  0.00,  85.00, 'GCash',       NULL,            '2026-12-08 13:30:00'),
(8,    2,  8,  2, 145.00,  0.00, 290.00, 'Cash',        NULL,            '2026-12-10 15:10:00'),
(9,    7,  9, 30,   4.50, 27.00, 108.00, 'Cash',        NULL,            '2026-12-12 10:05:00'),
(10,   3, 10, 14,  14.50,  0.00, 203.00, 'Debit Card',  'RX-2026-0005',  '2026-12-14 17:25:00'),
(11,  10, 11,  2,  98.00, 39.20, 156.80, 'Cash',        NULL,            '2026-12-16 11:45:00'),
(12,  11, 12, 20,   9.00,  0.00, 180.00, 'Maya',        'RX-2026-0006',  '2026-12-18 12:15:00');

-- =====================================================================
-- DEMONSTRATION QUERIES (for the video presentation)
-- =====================================================================

-- ---------------------------------------------------------------------
-- DEMO 1: SELECT with WHERE  -  medicines at or below their reorder level
-- ---------------------------------------------------------------------
-- SELECT medicine_id, medicine_name, generic_name, stock_quantity, reorder_level
-- FROM medicines
-- WHERE stock_quantity <= reorder_level;

-- ---------------------------------------------------------------------
-- DEMO 2: SELECT with ORDER BY  -  medicines sorted by soonest expiration
-- ---------------------------------------------------------------------
-- SELECT medicine_id, medicine_name, batch_number, expiration_date, stock_quantity
-- FROM medicines
-- ORDER BY expiration_date ASC;

-- ---------------------------------------------------------------------
-- DEMO 3: SELECT with JOIN  -  complete sales receipt view
-- ---------------------------------------------------------------------
-- SELECT s.sale_id, s.sale_date,
--        CONCAT(c.first_name, ' ', c.last_name) AS customer,
--        CONCAT(e.first_name, ' ', e.last_name) AS cashier,
--        m.medicine_name, s.quantity_sold, s.unit_price_at_sale,
--        s.discount_amount, s.total_amount, s.payment_method
-- FROM sales_transactions s
-- LEFT JOIN customers c ON s.customer_id = c.customer_id
-- JOIN employees e ON s.employee_id = e.employee_id
-- JOIN medicines m ON s.medicine_id = m.medicine_id
-- ORDER BY s.sale_date DESC;
