PRAGMA foreign_keys = ON;

-- СПРАВОЧНИКИ

CREATE TABLE IF NOT EXISTS forestries (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name     TEXT NOT NULL UNIQUE,
    district TEXT,
    area_ha  REAL
);

CREATE TABLE IF NOT EXISTS tree_species (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    code TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS vehicles (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    plate_number TEXT NOT NULL UNIQUE,
    vehicle_type TEXT,
    activity     TEXT,
    is_active    INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS drivers (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name       TEXT NOT NULL,
    employee_number TEXT UNIQUE,
    vehicle_id      INTEGER,
    is_active       INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id)
);


CREATE TABLE IF NOT EXISTS cutting_areas (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    number             TEXT NOT NULL UNIQUE,
    forestry_id        INTEGER NOT NULL,
    quarter            TEXT,
    plot               TEXT,
    area_ha            REAL,
    forest_type        TEXT,
    composition        TEXT,
    planned_volume_m3  REAL,
    completed_volume_m3 REAL NOT NULL DEFAULT 0,
    status             TEXT NOT NULL DEFAULT 'плановая'
                       CHECK (status IN ('плановая','в работе','закрыта')),
    start_date         TEXT,
    end_date           TEXT,
    FOREIGN KEY (forestry_id) REFERENCES forestries(id)
);

CREATE TABLE IF NOT EXISTS planned_by_species (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    cutting_area_id INTEGER NOT NULL,
    species_id      INTEGER NOT NULL,
    volume_m3       REAL NOT NULL CHECK (volume_m3 >= 0),
    UNIQUE (cutting_area_id, species_id),
    FOREIGN KEY (cutting_area_id) REFERENCES cutting_areas(id) ON DELETE CASCADE,
    FOREIGN KEY (species_id)      REFERENCES tree_species(id)
);

CREATE TABLE IF NOT EXISTS harvesting (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    date            TEXT NOT NULL,
    cutting_area_id INTEGER NOT NULL,
    species_id      INTEGER NOT NULL,
    volume_m3       REAL NOT NULL CHECK (volume_m3 >= 0),
    notes           TEXT,
    FOREIGN KEY (cutting_area_id) REFERENCES cutting_areas(id),
    FOREIGN KEY (species_id)      REFERENCES tree_species(id)
);

CREATE TABLE IF NOT EXISTS removal (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    date            TEXT NOT NULL,
    cutting_area_id INTEGER NOT NULL,
    species_id      INTEGER NOT NULL,
    volume_m3       REAL NOT NULL CHECK (volume_m3 >= 0),
    destination     TEXT,
    vehicle_id      INTEGER,
    driver_id       INTEGER,
    distance_km     REAL,
    quarter         TEXT,
    forestry_id     INTEGER,
    FOREIGN KEY (cutting_area_id) REFERENCES cutting_areas(id),
    FOREIGN KEY (species_id)      REFERENCES tree_species(id),
    FOREIGN KEY (vehicle_id)      REFERENCES vehicles(id),
    FOREIGN KEY (driver_id)       REFERENCES drivers(id),
    FOREIGN KEY (forestry_id)     REFERENCES forestries(id)
);

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL DEFAULT 'user'
                  CHECK (role IN ('user','master','admin'))
);

CREATE TABLE IF NOT EXISTS audit_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp   TEXT NOT NULL,
    username    TEXT,
    action      TEXT NOT NULL,
    entity_type TEXT,
    details     TEXT
);

-- СТАРТОВЫЕ ДАННЫЕ

INSERT OR IGNORE INTO tree_species (name, code) VALUES
    ('Сосна',  'PIN'),
    ('Ель',    'PIC'),
    ('Берёза', 'BET'),
    ('Осина',  'POP'),
    ('Ольха',  'ALN');

INSERT OR IGNORE INTO users (username, password_hash, role) VALUES
    ('admin',
     '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918',
     'admin'),
    ('master',
     '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918',
     'master'),
    ('user',
     '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918',
     'user');

-- ДЕМО-ДАННЫЕ

INSERT OR IGNORE INTO forestries (name, district, area_ha) VALUES
    ('Северное лесничество',    'Приозерский',  12500.0),
    ('Южное лесничество',       'Лужский',      9800.0),
    ('Восточное лесничество',   'Тихвинский',   14200.0),
    ('Западное лесничество',    'Кингисеппский',8700.0),
    ('Центральное лесничество', 'Гатчинский',   11300.0);

INSERT OR IGNORE INTO vehicles (plate_number, vehicle_type, activity, is_active) VALUES
    ('А123ВС47', 'Лесовоз',       'Вывозка',   1),
    ('Б456ДЕ47', 'Лесовоз',       'Вывозка',   1),
    ('В789ЖЗ47', 'Сортиментовоз', 'Вывозка',   1),
    ('Г012ИК47', 'Трактор',       'Трелёвка',  1),
    ('Д345ЛМ47', 'Погрузчик',     'Погрузка',  1),
    ('Е678НО47', 'Лесовоз',       'Вывозка',   0);

INSERT OR IGNORE INTO drivers (full_name, employee_number, vehicle_id, is_active) VALUES
    ('Иванов Иван Иванович',      'T-001', 1, 1),
    ('Петров Пётр Петрович',      'T-002', 2, 1),
    ('Сидоров Сидор Сидорович',   'T-003', 3, 1),
    ('Кузнецов Алексей Сергеевич','T-004', 4, 1),
    ('Смирнов Дмитрий Олегович',  'T-005', 5, 1),
    ('Васильев Андрей Павлович',  'T-006', 6, 0);

INSERT OR IGNORE INTO cutting_areas
    (number, forestry_id, quarter, plot, area_ha, forest_type, composition,
     planned_volume_m3, completed_volume_m3, status, start_date, end_date)
VALUES
    ('Л-001', 1, '12', '3',  8.5,  'Сосновый',    '7С3Б',   1200.0, 1200.0, 'закрыта',  '2026-01-10', '2026-03-20'),
    ('Л-002', 1, '12', '5',  6.2,  'Еловый',      '6Е4Б',    900.0,  900.0, 'закрыта',  '2026-02-01', '2026-04-15'),
    ('Л-003', 1, '14', '1',  10.0, 'Сосновый',    '8С2Б',   1500.0, 1100.0, 'в работе', '2026-03-05', '2026-06-30'),
    ('Л-004', 2, '03', '2',  7.4,  'Берёзовый',   '5Б3О2С', 1000.0,  500.0, 'в работе', '2026-04-01', '2026-07-15'),
    ('Л-005', 2, '05', '7',  9.1,  'Смешанный',   '4С3Е3Б', 1350.0,    0.0, 'плановая', '2026-05-01', '2026-08-30'),
    ('Л-006', 3, '08', '4',  11.3, 'Еловый',      '7Е2Б1О', 1700.0,  850.0, 'в работе', '2026-02-15', '2026-05-20'),
    ('Л-007', 3, '09', '6',  6.8,  'Осиновый',    '6О2Б2С',  950.0,    0.0, 'плановая', '2026-06-01', '2026-09-15'),
    ('Л-008', 4, '01', '8',  5.5,  'Сосновый',    '9С1Б',    800.0,  800.0, 'закрыта',  '2026-01-20', '2026-03-30'),
    ('Л-009', 4, '02', '2',  12.7, 'Смешанный',   '3С3Е2Б2О',1800.0, 1200.0, 'в работе', '2026-03-10', '2026-07-01'),
    ('Л-010', 5, '07', '5',  8.9,  'Берёзовый',   '6Б2О2С', 1100.0,    0.0, 'плановая', '2026-05-15', '2026-08-20'),
    ('Л-011', 5, '10', '1',  10.4, 'Сосновый',    '8С2Е',   1450.0,  700.0, 'в работе', '2026-04-10', '2026-07-25'),
    ('Л-012', 1, '15', '3',  6.0,  'Еловый',      '6Е4С',    950.0,    0.0, 'плановая', '2026-06-10', '2026-09-30'),
    ('Л-013', 2, '11', '4',  9.2,  'Еловый',      '8Е2Б',   1600.0,  400.0, 'в работе', '2026-07-01', '2026-10-15'),
    ('Л-014', 3, '16', '2',  7.8,  'Берёзовый',   '7Б3О',   1100.0,    0.0, 'плановая', '2026-08-01', '2026-11-20'),
    ('Л-015', 4, '04', '6',  14.5, 'Сосновый',    '9С1Е',   2000.0, 2000.0, 'закрыта',  '2026-02-10', '2026-05-15'),
    ('Л-016', 5, '13', '7',  5.4,  'Смешанный',   '5С2Б3Е',  850.0,  850.0, 'закрыта',  '2026-03-01', '2026-06-10'),
    ('Л-017', 1, '20', '1',  11.0, 'Осиновый',    '6О4Б',   1300.0,  300.0, 'в работе', '2026-09-01', '2026-12-15'),
    ('Л-018', 2, '22', '3',  8.0,  'Сосновый',    '10С',    1200.0,    0.0, 'плановая', '2026-10-01', '2027-01-20');

INSERT OR IGNORE INTO planned_by_species (cutting_area_id, species_id, volume_m3) VALUES
    (1, 1, 840.0), (1, 3, 360.0),
    (2, 2, 540.0), (2, 3, 360.0),
    (3, 1, 1200.0), (3, 3, 300.0),
    (4, 3, 500.0), (4, 4, 300.0), (4, 1, 200.0),
    (5, 1, 540.0), (5, 2, 405.0), (5, 3, 405.0),
    (6, 2, 1190.0), (6, 3, 340.0), (6, 5, 170.0),
    (7, 4, 570.0), (7, 3, 190.0), (7, 1, 190.0),
    (8, 1, 720.0), (8, 3, 80.0),
    (9, 1, 540.0), (9, 2, 540.0), (9, 3, 360.0), (9, 4, 360.0),
    (10, 3, 660.0), (10, 4, 220.0), (10, 1, 220.0),
    (11, 1, 1160.0), (11, 2, 290.0),
    (12, 2, 570.0), (12, 1, 380.0);

INSERT OR IGNORE INTO harvesting
    (date, cutting_area_id, species_id, volume_m3, notes)
VALUES
    ('2026-01-15', 1, 1, 300.0, 'Первая партия'),
    ('2026-01-22', 1, 1, 300.0, NULL),
    ('2026-02-05', 1, 3, 200.0, NULL),
    ('2026-02-18', 1, 1, 240.0, NULL),
    ('2026-03-02', 1, 3, 160.0, 'Завершение'),
    ('2026-02-10', 2, 2, 400.0, NULL),
    ('2026-03-01', 2, 2, 140.0, NULL),
    ('2026-03-20', 2, 3, 360.0, 'Завершение'),
    ('2026-03-10', 3, 1, 500.0, NULL),
    ('2026-04-12', 3, 1, 400.0, NULL),
    ('2026-05-05', 3, 3, 200.0, NULL),
    ('2026-04-15', 4, 3, 300.0, NULL),
    ('2026-05-20', 4, 4, 200.0, NULL),
    ('2026-02-20', 6, 2, 500.0, NULL),
    ('2026-04-05', 6, 2, 200.0, NULL),
    ('2026-04-25', 6, 3, 150.0, NULL),
    ('2026-02-01', 8, 1, 500.0, NULL),
    ('2026-03-15', 8, 1, 220.0, NULL),
    ('2026-03-25', 8, 3, 80.0,  'Завершение'),
    ('2026-04-20', 9, 1, 400.0, NULL),
    ('2026-05-15', 9, 2, 400.0, NULL),
    ('2026-06-01', 9, 3, 250.0, NULL),
    ('2026-06-10', 9, 4, 150.0, NULL),
    ('2026-05-01', 11, 1, 400.0, NULL),
    ('2026-06-05', 11, 1, 300.0, NULL),
    ('2026-07-05', 3, 1, 150.0, 'Июльская партия'),
    ('2026-07-20', 5, 1, 200.0, NULL),
    ('2026-08-10', 6, 2, 300.0, NULL),
    ('2026-08-25', 7, 4, 180.0, NULL),
    ('2026-09-05', 9, 1, 250.0, NULL),
    ('2026-09-18', 10, 3, 150.0, NULL),
    ('2026-10-02', 11, 1, 200.0, NULL),
    ('2026-10-15', 12, 2, 120.0, NULL),
    ('2026-11-03', 5, 3, 100.0, NULL),
    ('2026-11-20', 7, 3, 80.0,  NULL),
    ('2026-07-15', 13, 2, 400.0, 'Июльская'),
    ('2026-08-05', 13, 3, 200.0, NULL),
    ('2026-08-20', 14, 3, 300.0, NULL),
    ('2026-02-25', 15, 1, 800.0, NULL),
    ('2026-03-15', 15, 1, 700.0, NULL),
    ('2026-04-10', 15, 2, 500.0, 'Закрытие'),
    ('2026-03-20', 16, 1, 500.0, NULL),
    ('2026-04-25', 16, 3, 350.0, 'Закрытие'),
    ('2026-09-10', 17, 4, 300.0, NULL),
    ('2026-11-05', 11, 1, 150.0, NULL),
    ('2026-12-01', 3, 1, 100.0, 'Декабрьская'),
    ('2026-12-10', 5, 2, 120.0, NULL);

INSERT OR IGNORE INTO removal
    (date, cutting_area_id, species_id, volume_m3, destination,
     vehicle_id, driver_id, distance_km, quarter, forestry_id)
VALUES
    ('2026-01-20', 1, 1, 280.0, 'Склад №1',  1, 1, 25.0, '12', 1),
    ('2026-02-10', 1, 3, 180.0, 'Склад №1',  2, 2, 30.0, '12', 1),
    ('2026-03-10', 1, 1, 300.0, 'Склад №1',  1, 1, 25.0, '12', 1),
    ('2026-03-25', 2, 2, 500.0, 'Склад №2',  3, 3, 40.0, '12', 1),
    ('2026-04-05', 2, 3, 300.0, 'Склад №2',  3, 3, 40.0, '12', 1),
    ('2026-04-01', 3, 1, 400.0, 'Склад №1',  1, 1, 25.0, '14', 1),
    ('2026-05-01', 3, 1, 300.0, 'Склад №1',  2, 2, 30.0, '14', 1),
    ('2026-05-10', 4, 3, 250.0, 'Склад №3',  3, 3, 55.0, '03', 2),
    ('2026-05-25', 4, 4, 150.0, 'Склад №3',  3, 3, 55.0, '03', 2),
    ('2026-03-01', 6, 2, 400.0, 'Склад №2',  1, 1, 35.0, '08', 3),
    ('2026-05-01', 6, 2, 200.0, 'Склад №2',  2, 2, 35.0, '08', 3),
    ('2026-03-20', 8, 1, 450.0, 'Склад №4',  3, 3, 20.0, '01', 4),
    ('2026-03-28', 8, 3, 60.0,  'Склад №4',  3, 3, 20.0, '01', 4),
    ('2026-05-01', 9, 1, 350.0, 'Склад №4',  1, 1, 45.0, '02', 4),
    ('2026-06-05', 9, 2, 300.0, 'Склад №4',  2, 2, 45.0, '02', 4),
    ('2026-07-10', 3, 1, 140.0, 'Склад №1',  1, 1, 25.0, '14', 1),
    ('2026-08-15', 6, 2, 280.0, 'Склад №2',  3, 3, 35.0, '08', 3),
    ('2026-09-10', 9, 1, 240.0, 'Склад №4',  2, 2, 45.0, '02', 4),
    ('2026-10-10', 11, 1, 180.0, 'Склад №5', 1, 1, 50.0, '10', 5),
    ('2026-11-15', 5, 1, 150.0, 'Склад №2',  3, 3, 40.0, '05', 2),
    ('2026-07-25', 13, 2, 380.0, 'Склад №2',  1, 2, 35.0, '11', 2),
    ('2026-08-15', 14, 3, 280.0, 'Склад №3',  2, 3, 55.0, '16', 3),
    ('2026-03-05', 15, 1, 750.0, 'Склад №4',  3, 1, 20.0, '04', 4),
    ('2026-04-20', 15, 1, 650.0, 'Склад №4',  1, 2, 20.0, '04', 4),
    ('2026-05-10', 15, 2, 500.0, 'Склад №4',  2, 3, 20.0, '04', 4),
    ('2026-04-01', 16, 1, 480.0, 'Склад №5',  3, 1, 45.0, '13', 5),
    ('2026-05-15', 16, 3, 340.0, 'Склад №5',  1, 2, 45.0, '13', 5),
    ('2026-09-20', 17, 4, 250.0, 'Склад №1',  2, 3, 25.0, '20', 1),
    ('2026-12-05', 3, 1, 90.0,  'Склад №1',  1, 1, 25.0, '14', 1);

-- ПРЕДСТАВЛЕНИЯ

CREATE VIEW IF NOT EXISTS v_cutting_balance AS
SELECT
    ca.id                 AS cutting_area_id,
    ca.number             AS number,
    ca.status             AS status,
    f.name                AS forestry,
    ca.quarter            AS quarter,
    ca.plot               AS plot,
    ca.end_date           AS end_date,
    ca.planned_volume_m3  AS planned_m3,
    ca.completed_volume_m3 AS completed_m3,
    COALESCE(h.total, 0)  AS harvested_m3,
    COALESCE(r.total, 0)  AS removed_m3,
    ROUND(COALESCE(h.total, 0) - COALESCE(r.total, 0), 2) AS balance_m3,
    ROUND(CASE
        WHEN ca.planned_volume_m3 > 0
        THEN COALESCE(h.total, 0) * 100.0 / ca.planned_volume_m3
        ELSE 0
    END, 1) AS percent_plan,
    ROUND(CASE
        WHEN ca.planned_volume_m3 > 0
        THEN ca.completed_volume_m3 * 100.0 / ca.planned_volume_m3
        ELSE 0
    END, 1) AS percent_completed
FROM cutting_areas ca
LEFT JOIN forestries f ON f.id = ca.forestry_id
LEFT JOIN (SELECT cutting_area_id, SUM(volume_m3) total
           FROM harvesting GROUP BY cutting_area_id) h
       ON h.cutting_area_id = ca.id
LEFT JOIN (SELECT cutting_area_id, SUM(volume_m3) total
           FROM removal GROUP BY cutting_area_id) r
       ON r.cutting_area_id = ca.id;

CREATE VIEW IF NOT EXISTS v_harvest_by_species AS
SELECT ts.name AS species, ROUND(SUM(h.volume_m3), 2) AS total_m3
FROM harvesting h
JOIN tree_species ts ON ts.id = h.species_id
GROUP BY ts.name
ORDER BY total_m3 DESC;

CREATE VIEW IF NOT EXISTS v_plan_vs_fact_species AS
SELECT
    ca.id            AS cutting_area_id,
    ca.number        AS number,
    ts.name          AS species,
    pbs.volume_m3    AS planned_m3,
    COALESCE(h.total, 0) AS harvested_m3,
    ROUND(COALESCE(h.total, 0) - pbs.volume_m3, 2) AS diff_m3
FROM planned_by_species pbs
JOIN cutting_areas ca ON ca.id = pbs.cutting_area_id
JOIN tree_species ts  ON ts.id = pbs.species_id
LEFT JOIN (
    SELECT cutting_area_id, species_id, SUM(volume_m3) total
    FROM harvesting GROUP BY cutting_area_id, species_id
) h ON h.cutting_area_id = pbs.cutting_area_id
   AND h.species_id      = pbs.species_id
ORDER BY ca.number, ts.name;

CREATE VIEW IF NOT EXISTS v_removal_by_vehicle AS
SELECT v.plate_number, v.vehicle_type, v.activity,
       ROUND(SUM(r.volume_m3), 2) AS total_m3,
       COUNT(*) AS trips
FROM removal r
JOIN vehicles v ON v.id = r.vehicle_id
GROUP BY v.id
ORDER BY total_m3 DESC;

CREATE VIEW IF NOT EXISTS v_harvest_by_month AS
SELECT substr(date, 1, 7) AS month,
       ROUND(SUM(volume_m3), 2) AS total_m3
FROM harvesting
GROUP BY month
ORDER BY month;

CREATE VIEW IF NOT EXISTS v_top_cutting_areas AS
SELECT ca.number, f.name AS forestry,
       ROUND(SUM(h.volume_m3), 2) AS total_m3
FROM harvesting h
JOIN cutting_areas ca ON ca.id = h.cutting_area_id
LEFT JOIN forestries f ON f.id = ca.forestry_id
GROUP BY ca.id
ORDER BY total_m3 DESC
LIMIT 5;

CREATE VIEW IF NOT EXISTS v_removal_by_destination AS
SELECT COALESCE(destination, '(не указан)') AS destination,
       ROUND(SUM(volume_m3), 2) AS total_m3
FROM removal
GROUP BY destination
ORDER BY total_m3 DESC;

CREATE VIEW IF NOT EXISTS v_year_declaration AS
SELECT
    CAST(strftime('%Y', 'now') AS TEXT) AS year,
    ROUND(SUM(planned_volume_m3), 2)    AS declared_m3,
    ROUND(SUM(completed_volume_m3), 2)  AS completed_m3,
    ROUND((SELECT COALESCE(SUM(volume_m3),0) FROM harvesting
           WHERE substr(date,1,4) = strftime('%Y', 'now')), 2) AS harvested_year_m3
FROM cutting_areas
WHERE substr(COALESCE(start_date, '1970-01-01'),1,4) = strftime('%Y', 'now')
   OR status != 'закрыта';

-- ТРИГГЕРЫ

CREATE TRIGGER IF NOT EXISTS trg_removal_check_balance
BEFORE INSERT ON removal
BEGIN
    SELECT CASE
      WHEN (
        SELECT COALESCE(SUM(volume_m3), 0) FROM removal
        WHERE cutting_area_id = NEW.cutting_area_id
          AND species_id      = NEW.species_id
      ) + NEW.volume_m3
      >
      (
        SELECT COALESCE(SUM(volume_m3), 0) FROM harvesting
        WHERE cutting_area_id = NEW.cutting_area_id
          AND species_id      = NEW.species_id
      )
      THEN RAISE(ABORT, 'Нельзя вывезти больше, чем заготовлено по этой породе')
    END;
END;

CREATE TRIGGER IF NOT EXISTS trg_harvest_set_status
AFTER INSERT ON harvesting
BEGIN
    UPDATE cutting_areas
    SET status = 'в работе'
    WHERE id = NEW.cutting_area_id AND status = 'плановая';
END;

CREATE TRIGGER IF NOT EXISTS trg_cutting_area_no_delete
BEFORE DELETE ON cutting_areas
BEGIN
    SELECT CASE
      WHEN (SELECT COUNT(*) FROM harvesting WHERE cutting_area_id = OLD.id) > 0
        OR (SELECT COUNT(*) FROM removal    WHERE cutting_area_id = OLD.id) > 0
      THEN RAISE(ABORT, 'Нельзя удалить лесосеку с данными заготовки/вывозки')
    END;
END;

-- Автозакрытие лесосеки при достижении плана (при добавлении заготовки)
CREATE TRIGGER IF NOT EXISTS trg_auto_close_on_harvest_insert
AFTER INSERT ON harvesting
BEGIN
    UPDATE cutting_areas
    SET status = 'закрыта'
    WHERE id = NEW.cutting_area_id
      AND planned_volume_m3 > 0
      AND (
          SELECT COALESCE(SUM(volume_m3), 0) FROM harvesting
          WHERE cutting_area_id = NEW.cutting_area_id
      ) >= planned_volume_m3;
END;

-- Возврат в статус "в работе", если факт стал меньше плана (при удалении заготовки)
CREATE TRIGGER IF NOT EXISTS trg_auto_open_on_harvest_delete
AFTER DELETE ON harvesting
BEGIN
    UPDATE cutting_areas
    SET status = 'в работе'
    WHERE id = OLD.cutting_area_id
      AND status = 'закрыта'
      AND (
          SELECT COALESCE(SUM(volume_m3), 0) FROM harvesting
          WHERE cutting_area_id = OLD.cutting_area_id
      ) < planned_volume_m3;
END;

CREATE TRIGGER IF NOT EXISTS trg_no_delete_harvesting_if_removed
BEFORE DELETE ON harvesting
BEGIN
    SELECT CASE
      WHEN (
        SELECT COALESCE(SUM(volume_m3), 0) FROM removal
        WHERE cutting_area_id = OLD.cutting_area_id
          AND species_id      = OLD.species_id
      ) > (
        SELECT COALESCE(SUM(volume_m3), 0) FROM harvesting
        WHERE cutting_area_id = OLD.cutting_area_id
          AND species_id      = OLD.species_id
      ) - OLD.volume_m3
      THEN RAISE(ABORT, 'Нельзя удалить заготовку, так как этот объём уже частично или полностью вывезен')
    END;
END;

CREATE TRIGGER IF NOT EXISTS trg_no_delete_driver_with_removals
BEFORE DELETE ON drivers
BEGIN
    SELECT CASE
      WHEN (SELECT COUNT(*) FROM removal WHERE driver_id = OLD.id) > 0
      THEN RAISE(ABORT, 'Нельзя удалить водителя, так как он указан в записях о вывозке')
    END;
END;

CREATE TRIGGER IF NOT EXISTS trg_no_delete_vehicle_with_removals
BEFORE DELETE ON vehicles
BEGIN
    SELECT CASE
      WHEN (SELECT COUNT(*) FROM removal WHERE vehicle_id = OLD.id) > 0
      THEN RAISE(ABORT, 'Нельзя удалить технику, так как она указана в записях о вывозке')
    END;
END;
