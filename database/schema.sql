-- national_db: Simulates national ID database (e.g., passport, driver’s license)
CREATE TABLE IF NOT EXISTS national_db (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    national_id TEXT UNIQUE NOT NULL,    -- e.g., "NIN-2023-98765"
    face_embedding BLOB,                 -- Serialized numpy array (128-dim) for matching
    status TEXT DEFAULT 'normal',        -- 'normal', 'wanted', 'missing', 'deceased'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- vehicle_db: Simulates vehicle registration database
CREATE TABLE IF NOT EXISTS vehicle_db (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plate_number TEXT UNIQUE NOT NULL,   -- e.g., "ABC123"
    owner_national_id TEXT NOT NULL,     -- Links to national_db.national_id
    vin TEXT,                            -- Vehicle Identification Number
    make TEXT,                           -- e.g., "Toyota"
    model TEXT,                          -- e.g., "Corolla"
    color TEXT,                          -- e.g., "Blue"
    status TEXT DEFAULT 'registered',    -- 'registered', 'stolen', 'unregistered', 'suspended'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- log_entries: All detection events (for dashboard)
CREATE TABLE IF NOT EXISTS log_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,             -- Stored as TEXT for simplicity (YYYYMMDD_HHMMSS)
    type TEXT NOT NULL,                  -- 'face' or 'plate'
    event TEXT NOT NULL,                 -- 'match', 'unknown', 'alert', 'face_alert_wanted', 'plate_alert_stolen'
    face_name TEXT,                      -- If face match or owner of plate
    plate_number TEXT,                   -- If plate match
    national_id TEXT,                    -- Linked ID (from face or plate owner)
    vehicle_make TEXT,                   -- If vehicle match
    confidence REAL,                     -- Detection confidence (0–1)
    image_path TEXT,                     -- Path to saved image relative to project root
    is_alert BOOLEAN DEFAULT FALSE,      -- True if defaulter/stolen
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);