PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS users(
 id TEXT PRIMARY KEY, role TEXT NOT NULL, name TEXT NOT NULL, hash TEXT NOT NULL,
 route TEXT, stop TEXT, buses TEXT DEFAULT '', email TEXT UNIQUE, active INTEGER DEFAULT 1,
 prefs TEXT DEFAULT '{"enabled":true,"stops":2,"minutes":5,"vibrate":true,"days":[0,1,2,3,4,5,6]}');
CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, uid TEXT REFERENCES users, expires INTEGER);
CREATE TABLE IF NOT EXISTS codes(email TEXT PRIMARY KEY, digest TEXT, expires INTEGER, attempts INTEGER);
CREATE TABLE IF NOT EXISTS trips(
 id INTEGER PRIMARY KEY, driver TEXT REFERENCES users, day TEXT, direction TEXT, slot TEXT, bus TEXT,
 path TEXT, idx INTEGER DEFAULT 0, phase TEXT DEFAULT 'moving', started INTEGER,
 arrived INTEGER, deadline INTEGER, ended INTEGER, capacity TEXT DEFAULT 'Not reported',
 lat REAL, lon REAL, gps INTEGER, accuracy REAL, updated INTEGER);
CREATE UNIQUE INDEX IF NOT EXISTS driver_busy ON trips(driver) WHERE ended IS NULL;
CREATE UNIQUE INDEX IF NOT EXISTS bus_busy ON trips(bus) WHERE ended IS NULL;
CREATE TABLE IF NOT EXISTS claims(day TEXT, direction TEXT, slot TEXT, route TEXT, trip INTEGER REFERENCES trips,
 PRIMARY KEY(day,direction,slot,route));
CREATE TABLE IF NOT EXISTS holds(
 id INTEGER PRIMARY KEY, day TEXT, direction TEXT, uid TEXT REFERENCES users, route TEXT, stop TEXT,
 status TEXT, stamp INTEGER, trip INTEGER REFERENCES trips, UNIQUE(day,direction,uid));
CREATE TABLE IF NOT EXISTS messages(
 id INTEGER PRIMARY KEY, uid TEXT REFERENCES users, created INTEGER, body TEXT, kind TEXT, seen INTEGER DEFAULT 0,
 dedup TEXT, UNIQUE(uid,dedup));
CREATE INDEX IF NOT EXISTS inbox ON messages(uid,id);
CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY, uid TEXT REFERENCES users, trip INTEGER REFERENCES trips,
 created INTEGER, kind TEXT, details TEXT, lat REAL, lon REAL, delivery TEXT DEFAULT 'Saved locally');
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, trip INTEGER REFERENCES trips, stamp INTEGER, stop TEXT, action TEXT);
