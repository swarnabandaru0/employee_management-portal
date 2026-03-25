-- USERS TABLE
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT NOT NULL,
    name TEXT,
    email TEXT,
    role TEXT,
    profile_pic TEXT
);

--------------------------------------------------

-- DEPARTMENT TABLE
CREATE TABLE department (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dept_name TEXT NOT NULL
);

--------------------------------------------------

-- EMPLOYEE TABLE
CREATE TABLE employee (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    department_id INTEGER,
    role TEXT,
    join_date TEXT,
    
    FOREIGN KEY (department_id) REFERENCES department(id)
);

--------------------------------------------------

-- ACTIVITY LOG TABLE
CREATE TABLE activity_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id)
);