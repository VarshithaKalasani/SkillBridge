import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash


DATABASE = "skillbridge.db"


# ============================================
# DATABASE CONNECTION
# ============================================

def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# ============================================
# CREATE TABLES
# ============================================

def init_database():

    conn = get_connection()
    cursor = conn.cursor()

    # ----------------------------------------
    # Users
    # ----------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT NOT NULL,

            email TEXT UNIQUE NOT NULL,

            password TEXT NOT NULL,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ----------------------------------------
    # Analysis History
    # ----------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analyses (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id INTEGER NOT NULL,

            job_role TEXT NOT NULL,

            skill_match REAL,

            placement_probability REAL,

            readiness TEXT,

            recommended_skills TEXT,

            projects TEXT,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (user_id)
                REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


# ============================================
# CREATE USER
# ============================================

def create_user(name, email, password):

    conn = get_connection()
    cursor = conn.cursor()

    hashed_password = generate_password_hash(password)

    try:

        cursor.execute("""
            INSERT INTO users
            (name, email, password)

            VALUES (?, ?, ?)
        """, (
            name,
            email.lower(),
            hashed_password
        ))

        conn.commit()

        user_id = cursor.lastrowid

        return user_id

    except sqlite3.IntegrityError:

        return None

    finally:

        conn.close()


# ============================================
# GET USER
# ============================================

def get_user_by_email(email):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM users
        WHERE email = ?
    """, (
        email.lower(),
    ))

    user = cursor.fetchone()

    conn.close()

    return user


# ============================================
# VERIFY PASSWORD
# ============================================

def verify_password(password, hashed_password):

    return check_password_hash(
        hashed_password,
        password
    )


# ============================================
# GET USER BY ID
# ============================================

def get_user_by_id(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, email, created_at
        FROM users
        WHERE id = ?
    """, (
        user_id,
    ))

    user = cursor.fetchone()

    conn.close()

    return user


# ============================================
# SAVE ANALYSIS
# ============================================

def save_analysis(
    user_id,
    job_role,
    skill_match,
    placement_probability,
    readiness,
    recommended_skills,
    projects
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO analyses (

            user_id,
            job_role,
            skill_match,
            placement_probability,
            readiness,
            recommended_skills,
            projects

        )

        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (

        user_id,
        job_role,
        skill_match,
        placement_probability,
        readiness,
        recommended_skills,
        projects

    ))

    conn.commit()

    analysis_id = cursor.lastrowid

    conn.close()

    return analysis_id


# ============================================
# GET USER ANALYSIS HISTORY
# ============================================

def get_user_analyses(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *

        FROM analyses

        WHERE user_id = ?

        ORDER BY created_at DESC
    """, (
        user_id,
    ))

    analyses = cursor.fetchall()

    conn.close()

    return analyses