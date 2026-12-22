from __future__ import annotations
import os, sqlite3, hashlib, hmac, secrets
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(os.getenv("LIFELINK_DB_PATH", "lifelink.db"))

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB_PATH, timeout=20)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c

def _hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 240_000)
    return salt.hex() + "$" + digest.hex()

def _check_password(password, stored):
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 240_000)
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError):
        return False

def init_db():
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
          email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL,
          role TEXT NOT NULL DEFAULT 'Community Member', city TEXT DEFAULT 'Chennai',
          phone TEXT DEFAULT '', created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS requests(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
          category TEXT NOT NULL, details TEXT NOT NULL, area TEXT NOT NULL,
          urgency TEXT NOT NULL DEFAULT 'Normal', status TEXT NOT NULL DEFAULT 'Submitted',
          assigned_ngo_id INTEGER, admin_note TEXT DEFAULT '', created_at TEXT NOT NULL,
          updated_at TEXT NOT NULL, FOREIGN KEY(user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS ngos(
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, services TEXT NOT NULL,
          area TEXT NOT NULL, contact TEXT NOT NULL, website TEXT DEFAULT '',
          submitted_by INTEGER, verification TEXT NOT NULL DEFAULT 'Pending review',
          created_at TEXT NOT NULL, FOREIGN KEY(submitted_by) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS events(
          id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
          description TEXT NOT NULL, area TEXT NOT NULL, event_date TEXT NOT NULL,
          capacity INTEGER DEFAULT 0, created_by INTEGER, created_at TEXT NOT NULL,
          FOREIGN KEY(created_by) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS event_signups(
          id INTEGER PRIMARY KEY AUTOINCREMENT, event_id INTEGER NOT NULL,
          user_id INTEGER NOT NULL, created_at TEXT NOT NULL,
          UNIQUE(event_id,user_id), FOREIGN KEY(event_id) REFERENCES events(id),
          FOREIGN KEY(user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS volunteer_profiles(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL UNIQUE,
          skills TEXT NOT NULL, availability TEXT NOT NULL, area TEXT NOT NULL,
          interests TEXT DEFAULT '', created_at TEXT NOT NULL,
          FOREIGN KEY(user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS volunteer_signups(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
          opportunity TEXT NOT NULL, message TEXT DEFAULT '',
          status TEXT NOT NULL DEFAULT 'Pending', created_at TEXT NOT NULL,
          FOREIGN KEY(user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS notifications(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
          message TEXT NOT NULL, is_read INTEGER NOT NULL DEFAULT 0,
          created_at TEXT NOT NULL, FOREIGN KEY(user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS feedback(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
          category TEXT NOT NULL, message TEXT NOT NULL,
          status TEXT NOT NULL DEFAULT 'Open', created_at TEXT NOT NULL,
          FOREIGN KEY(user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS support_offers(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
          category TEXT NOT NULL, title TEXT NOT NULL, details TEXT NOT NULL,
          area TEXT NOT NULL, contact TEXT NOT NULL,
          status TEXT NOT NULL DEFAULT 'Available', created_at TEXT NOT NULL,
          FOREIGN KEY(user_id) REFERENCES users(id)
        );
        """)
        # Backward-compatible additions for databases created by earlier LifeLink versions.
        _add_column(c, "users", "phone", "TEXT DEFAULT ''")
        for name, declaration in [
            ("urgency", "TEXT NOT NULL DEFAULT 'Normal'"),
            ("assigned_ngo_id", "INTEGER"),
            ("admin_note", "TEXT DEFAULT ''"),
            ("updated_at", "TEXT DEFAULT ''"),
        ]:
            _add_column(c, "requests", name, declaration)
        _add_column(c, "ngos", "website", "TEXT DEFAULT ''")
        _add_column(c, "events", "capacity", "INTEGER DEFAULT 0")
        c.execute("UPDATE requests SET updated_at=created_at WHERE updated_at IS NULL OR updated_at=''")

def _add_column(c, table, column, declaration):
    cols = {r["name"] for r in c.execute(f"PRAGMA table_info({table})")}
    if column not in cols:
        c.execute(f"ALTER TABLE {table} ADD COLUMN {column} {declaration}")

def create_user(name, email, password, role, city, phone=""):
    with connect() as c:
        try:
            c.execute("INSERT INTO users(name,email,password_hash,role,city,phone,created_at) VALUES(?,?,?,?,?,?,?)",
                      (name.strip(), email.strip().lower(), _hash_password(password), role, city.strip(), phone.strip(), now()))
        except sqlite3.IntegrityError:
            raise ValueError("An account with that email already exists.")

def verify_user(email, password):
    with connect() as c:
        row = c.execute("SELECT * FROM users WHERE email=?", (email.strip().lower(),)).fetchone()
        if row and _check_password(password, row["password_hash"]):
            data = dict(row); data.pop("password_hash", None); return data
    return None

def get_user(user_id):
    with connect() as c:
        row = c.execute("SELECT id,name,email,role,city,phone,created_at FROM users WHERE id=?", (user_id,)).fetchone()
        return dict(row) if row else None

def update_profile(user_id, name, city, phone):
    with connect() as c:
        c.execute("UPDATE users SET name=?,city=?,phone=? WHERE id=?", (name.strip(), city.strip(), phone.strip(), user_id))

def create_request(user_id, category, details, area, urgency="Normal"):
    with connect() as c:
        cur = c.execute("""INSERT INTO requests(user_id,category,details,area,urgency,created_at,updated_at)
                           VALUES(?,?,?,?,?,?,?)""", (user_id,category,details,area,urgency,now(),now()))
        rid = cur.lastrowid
        _notify(c, user_id, f"Your {category.lower()} request #{rid} has been submitted.")
        return rid

def list_requests(category=None, user_id=None, status=None, limit=200):
    sql = """SELECT r.*,u.name AS requester,u.email AS requester_email,
             n.name AS ngo_name FROM requests r JOIN users u ON u.id=r.user_id
             LEFT JOIN ngos n ON n.id=r.assigned_ngo_id WHERE 1=1"""
    params=[]
    if category: sql += " AND r.category=?"; params.append(category)
    if user_id is not None: sql += " AND r.user_id=?"; params.append(user_id)
    if status: sql += " AND r.status=?"; params.append(status)
    sql += " ORDER BY r.id DESC LIMIT ?"; params.append(int(limit))
    with connect() as c: return [dict(x) for x in c.execute(sql,params).fetchall()]

def update_request_status(request_id, status, admin_note="", assigned_ngo_id=None):
    allowed={"Submitted","Under review","Matched","In progress","Completed","Unable to fulfil"}
    if status not in allowed: raise ValueError("Invalid request status.")
    with connect() as c:
        row=c.execute("SELECT user_id,category FROM requests WHERE id=?",(request_id,)).fetchone()
        if not row: raise ValueError("Request not found.")
        c.execute("""UPDATE requests SET status=?,admin_note=?,assigned_ngo_id=?,updated_at=? WHERE id=?""",
                  (status,admin_note,assigned_ngo_id,now(),request_id))
        _notify(c,row["user_id"],f"Update on request #{request_id}: {status}.")

def list_ngos(verified_only=False, search=""):
    sql="SELECT n.*,u.name AS submitter FROM ngos n LEFT JOIN users u ON u.id=n.submitted_by WHERE 1=1"
    params=[]
    if verified_only: sql += " AND n.verification='Verified'"
    if search:
        sql += " AND (n.name LIKE ? OR n.services LIKE ? OR n.area LIKE ?)"
        params += [f"%{search}%"]*3
    sql += " ORDER BY CASE n.verification WHEN 'Verified' THEN 0 ELSE 1 END,n.name"
    with connect() as c: return [dict(x) for x in c.execute(sql,params).fetchall()]

def add_ngo(name,services,area,contact,submitted_by,website=""):
    with connect() as c:
        cur=c.execute("""INSERT INTO ngos(name,services,area,contact,website,submitted_by,created_at)
                         VALUES(?,?,?,?,?,?,?)""",(name,services,area,contact,website,submitted_by,now()))
        return cur.lastrowid

def review_ngo(ngo_id, verification):
    if verification not in {"Verified","Rejected","Pending review"}: raise ValueError("Invalid verification status.")
    with connect() as c: c.execute("UPDATE ngos SET verification=? WHERE id=?",(verification,ngo_id))

def list_events(search=""):
    sql="""SELECT e.*,u.name AS organiser,(SELECT COUNT(*) FROM event_signups s WHERE s.event_id=e.id) AS attendees
           FROM events e LEFT JOIN users u ON u.id=e.created_by WHERE 1=1"""
    params=[]
    if search: sql += " AND (e.title LIKE ? OR e.description LIKE ? OR e.area LIKE ?)"; params += [f"%{search}%"]*3
    sql += " ORDER BY e.event_date ASC"
    with connect() as c: return [dict(x) for x in c.execute(sql,params).fetchall()]

def add_event(title,description,area,event_date,created_by,capacity=0):
    with connect() as c:
        cur=c.execute("""INSERT INTO events(title,description,area,event_date,capacity,created_by,created_at)
                         VALUES(?,?,?,?,?,?,?)""",(title,description,area,event_date,int(capacity),created_by,now()))
        return cur.lastrowid

def signup_event(event_id,user_id):
    with connect() as c:
        event=c.execute("SELECT capacity FROM events WHERE id=?",(event_id,)).fetchone()
        if not event: raise ValueError("Event not found.")
        count=c.execute("SELECT COUNT(*) FROM event_signups WHERE event_id=?",(event_id,)).fetchone()[0]
        if event["capacity"] and count >= event["capacity"]: raise ValueError("This event is full.")
        try: c.execute("INSERT INTO event_signups(event_id,user_id,created_at) VALUES(?,?,?)",(event_id,user_id,now()))
        except sqlite3.IntegrityError: raise ValueError("You have already registered for this event.")
        _notify(c,user_id,"Your event registration is confirmed.")

def my_event_signups(user_id):
    with connect() as c:
        return [dict(x) for x in c.execute("""SELECT e.*,s.created_at AS signup_at FROM event_signups s
          JOIN events e ON e.id=s.event_id WHERE s.user_id=? ORDER BY e.event_date""",(user_id,)).fetchall()]

def save_volunteer_profile(user_id,skills,availability,area,interests):
    with connect() as c:
        c.execute("""INSERT INTO volunteer_profiles(user_id,skills,availability,area,interests,created_at)
        VALUES(?,?,?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET skills=excluded.skills,
        availability=excluded.availability,area=excluded.area,interests=excluded.interests""",
        (user_id,skills,availability,area,interests,now()))

def volunteer_profile(user_id):
    with connect() as c:
        r=c.execute("SELECT * FROM volunteer_profiles WHERE user_id=?",(user_id,)).fetchone()
        return dict(r) if r else None

def list_volunteers():
    with connect() as c:
        return [dict(x) for x in c.execute("""SELECT v.*,u.name,u.email FROM volunteer_profiles v
        JOIN users u ON u.id=v.user_id ORDER BY v.created_at DESC""").fetchall()]

def volunteer_signup(user_id,opportunity,message):
    with connect() as c:
        c.execute("INSERT INTO volunteer_signups(user_id,opportunity,message,created_at) VALUES(?,?,?,?)",
                  (user_id,opportunity,message,now()))
        _notify(c,user_id,f"Your volunteer interest for '{opportunity}' was recorded.")

def list_volunteer_signups():
    with connect() as c:
        return [dict(x) for x in c.execute("""SELECT v.*,u.name,u.email FROM volunteer_signups v
        JOIN users u ON u.id=v.user_id ORDER BY v.id DESC""").fetchall()]

def update_volunteer_status(signup_id,status):
    if status not in {"Pending","Contacted","Accepted","Declined"}: raise ValueError("Invalid status.")
    with connect() as c:
        r=c.execute("SELECT user_id,opportunity FROM volunteer_signups WHERE id=?",(signup_id,)).fetchone()
        if not r: raise ValueError("Signup not found.")
        c.execute("UPDATE volunteer_signups SET status=? WHERE id=?",(status,signup_id))
        _notify(c,r["user_id"],f"Volunteer update for {r['opportunity']}: {status}.")

def _notify(c,user_id,message):
    c.execute("INSERT INTO notifications(user_id,message,created_at) VALUES(?,?,?)",(user_id,message,now()))

def notifications_for(user_id,unread_only=False):
    sql="SELECT * FROM notifications WHERE user_id=?"
    if unread_only: sql += " AND is_read=0"
    sql += " ORDER BY id DESC"
    with connect() as c: return [dict(x) for x in c.execute(sql,(user_id,)).fetchall()]

def mark_notifications_read(user_id):
    with connect() as c: c.execute("UPDATE notifications SET is_read=1 WHERE user_id=?",(user_id,))

def submit_feedback(user_id,category,message):
    with connect() as c:
        c.execute("INSERT INTO feedback(user_id,category,message,created_at) VALUES(?,?,?,?)",(user_id,category,message,now()))

def list_feedback():
    with connect() as c:
        return [dict(x) for x in c.execute("""SELECT f.*,u.name,u.email FROM feedback f
          LEFT JOIN users u ON u.id=f.user_id ORDER BY f.id DESC""").fetchall()]

def impact_stats():
    with connect() as c:
        return {
          "users":c.execute("SELECT COUNT(*) FROM users").fetchone()[0],
          "requests":c.execute("SELECT COUNT(*) FROM requests").fetchone()[0],
          "completed":c.execute("SELECT COUNT(*) FROM requests WHERE status='Completed'").fetchone()[0],
          "ngos":c.execute("SELECT COUNT(*) FROM ngos WHERE verification='Verified'").fetchone()[0],
          "events":c.execute("SELECT COUNT(*) FROM events").fetchone()[0],
          "volunteers":c.execute("SELECT COUNT(*) FROM volunteer_profiles").fetchone()[0],
          "offers":c.execute("SELECT COUNT(*) FROM support_offers WHERE status='Available'").fetchone()[0],
        }


def ensure_admin(email, password, name="LifeLink Administrator", city="Chennai"):
    if not email or not password:
        return
    with connect() as c:
        row=c.execute("SELECT id FROM users WHERE email=?",(email.strip().lower(),)).fetchone()
        if row:
            c.execute("UPDATE users SET role='Administrator' WHERE id=?",(row["id"],))
        else:
            c.execute("INSERT INTO users(name,email,password_hash,role,city,created_at) VALUES(?,?,?,?,?,?)",
                      (name,email.strip().lower(),_hash_password(password),"Administrator",city,now()))


def add_support_offer(user_id, category, title, details, area, contact):
    with connect() as c:
        cur=c.execute("""INSERT INTO support_offers(user_id,category,title,details,area,contact,created_at)
                         VALUES(?,?,?,?,?,?,?)""",(user_id,category,title,details,area,contact,now()))
        return cur.lastrowid

def list_support_offers(category=None, search=""):
    sql="""SELECT o.*,u.name AS provider FROM support_offers o
           JOIN users u ON u.id=o.user_id WHERE o.status='Available'"""
    params=[]
    if category: sql += " AND o.category=?"; params.append(category)
    if search:
        sql += " AND (o.title LIKE ? OR o.details LIKE ? OR o.area LIKE ?)"
        params += [f"%{search}%"]*3
    sql += " ORDER BY o.id DESC"
    with connect() as c: return [dict(x) for x in c.execute(sql,params).fetchall()]

def close_support_offer(offer_id, user_id, admin=False):
    with connect() as c:
        if admin:
            c.execute("UPDATE support_offers SET status='Closed' WHERE id=?",(offer_id,))
        else:
            c.execute("UPDATE support_offers SET status='Closed' WHERE id=? AND user_id=?",(offer_id,user_id))

def my_support_offers(user_id):
    with connect() as c:
        return [dict(x) for x in c.execute("SELECT * FROM support_offers WHERE user_id=? ORDER BY id DESC",(user_id,)).fetchall()]
