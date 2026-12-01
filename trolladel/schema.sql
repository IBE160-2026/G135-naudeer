CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE, name TEXT NOT NULL,
 password_hash TEXT NOT NULL, contact TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS items (
 id INTEGER PRIMARY KEY, owner_id INTEGER NOT NULL REFERENCES users(id),
 title TEXT NOT NULL, description TEXT NOT NULL, condition TEXT NOT NULL,
 area TEXT NOT NULL, image TEXT NOT NULL,
 daily_price_ore INTEGER NOT NULL DEFAULT 0 CHECK(daily_price_ore BETWEEN 0 AND 9999999)
);
CREATE TABLE IF NOT EXISTS item_images (
 item_id INTEGER NOT NULL REFERENCES items(id), filename TEXT NOT NULL,
 position INTEGER NOT NULL CHECK(position BETWEEN 1 AND 5),
 PRIMARY KEY(item_id,position), UNIQUE(item_id,filename)
);
CREATE TABLE IF NOT EXISTS loans (
 id INTEGER PRIMARY KEY, item_id INTEGER NOT NULL REFERENCES items(id),
 borrower_id INTEGER NOT NULL REFERENCES users(id), start_date TEXT NOT NULL,
 end_date TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'REQUESTED'
 CHECK(state IN ('REQUESTED','ACCEPTED','DECLINED','CANCELLED','COLLECTED','RETURNED')),
 daily_price_ore INTEGER NOT NULL DEFAULT 0 CHECK(daily_price_ore BETWEEN 0 AND 9999999),
 total_price_ore INTEGER NOT NULL DEFAULT 0 CHECK(total_price_ore >= 0),
 CHECK(end_date >= start_date)
);
CREATE INDEX IF NOT EXISTS loans_availability ON loans(item_id,state,start_date,end_date);
CREATE TABLE IF NOT EXISTS events (
 id INTEGER PRIMARY KEY, loan_id INTEGER NOT NULL REFERENCES loans(id),
 actor_id INTEGER NOT NULL REFERENCES users(id), action TEXT NOT NULL,
 occurred_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 UNIQUE(loan_id,action)
);
CREATE TABLE IF NOT EXISTS messages (
 id INTEGER PRIMARY KEY, loan_id INTEGER NOT NULL REFERENCES loans(id),
 sender_id INTEGER NOT NULL REFERENCES users(id), body TEXT NOT NULL CHECK(length(body) BETWEEN 1 AND 2000),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, read_at TEXT
);
CREATE INDEX IF NOT EXISTS messages_thread ON messages(loan_id,id);
CREATE TABLE IF NOT EXISTS event_reads (
 event_id INTEGER NOT NULL REFERENCES events(id), user_id INTEGER NOT NULL REFERENCES users(id),
 PRIMARY KEY(event_id,user_id)
);
CREATE TABLE IF NOT EXISTS feedback (
 id INTEGER PRIMARY KEY,
 submission_token TEXT NOT NULL UNIQUE, visitor_token TEXT NOT NULL,
 rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
 worked TEXT NOT NULL CHECK(length(worked) <= 1000),
 improve TEXT NOT NULL CHECK(length(improve) <= 1000),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS feedback_rate ON feedback(visitor_token,created_at);
CREATE TABLE IF NOT EXISTS favorites (
 user_id INTEGER NOT NULL REFERENCES users(id),
 item_id INTEGER NOT NULL REFERENCES items(id),
 PRIMARY KEY(user_id,item_id)
);
CREATE TABLE IF NOT EXISTS community_posts (
 id INTEGER PRIMARY KEY, author_id INTEGER NOT NULL REFERENCES users(id),
 submission_token TEXT NOT NULL UNIQUE, place TEXT NOT NULL,
 kind TEXT NOT NULL CHECK(kind IN ('discussion','help_need','help_offer','job','sale','giveaway','event')),
 title TEXT NOT NULL CHECK(length(title) BETWEEN 1 AND 120),
 body TEXT NOT NULL CHECK(length(body) BETWEEN 1 AND 2000),
 price_ore INTEGER CHECK(price_ore BETWEEN 1 AND 9999999),
 state TEXT NOT NULL DEFAULT 'OPEN' CHECK(state IN ('OPEN','CLOSED','WITHDRAWN')),
 hidden INTEGER NOT NULL DEFAULT 0 CHECK(hidden IN (0,1)),
 version INTEGER NOT NULL DEFAULT 1 CHECK(version>=1),
 edited_at TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CHECK((kind='sale' AND price_ore IS NOT NULL) OR (kind<>'sale' AND price_ore IS NULL))
);
CREATE INDEX IF NOT EXISTS community_feed ON community_posts(place,hidden,state,id);
CREATE TABLE IF NOT EXISTS community_edits (
 id INTEGER PRIMARY KEY, post_id INTEGER NOT NULL REFERENCES community_posts(id),
 actor_id INTEGER NOT NULL REFERENCES users(id),
 version INTEGER NOT NULL CHECK(version>=2),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(post_id,version)
);
CREATE INDEX IF NOT EXISTS community_edit_rate ON community_edits(actor_id,created_at);
CREATE TABLE IF NOT EXISTS community_replies (
 id INTEGER PRIMARY KEY, post_id INTEGER NOT NULL REFERENCES community_posts(id),
 author_id INTEGER NOT NULL REFERENCES users(id), submission_token TEXT NOT NULL UNIQUE,
 body TEXT NOT NULL CHECK(length(body) BETWEEN 1 AND 1000),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS community_thread ON community_replies(post_id,id);
CREATE TABLE IF NOT EXISTS community_offers (
 id INTEGER PRIMARY KEY, post_id INTEGER NOT NULL REFERENCES community_posts(id),
 sender_id INTEGER NOT NULL REFERENCES users(id),
 body TEXT NOT NULL CHECK(length(body) BETWEEN 1 AND 1000),
 amount_ore INTEGER CHECK(amount_ore BETWEEN 0 AND 9999999),
 updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(post_id,sender_id)
);
CREATE TABLE IF NOT EXISTS community_activity (
 id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
 action TEXT NOT NULL CHECK(action IN ('post','reply','offer','report')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS community_rate ON community_activity(user_id,action,created_at);
CREATE TABLE IF NOT EXISTS community_reports (
 id INTEGER PRIMARY KEY, post_id INTEGER NOT NULL REFERENCES community_posts(id),
 reporter_id INTEGER NOT NULL REFERENCES users(id),
 reason TEXT NOT NULL CHECK(reason IN ('privacy','harassment','spam','unsafe','other')),
 note TEXT NOT NULL DEFAULT '' CHECK(length(note)<=300),
 state TEXT NOT NULL DEFAULT 'OPEN' CHECK(state IN ('OPEN','REVIEWED')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(post_id,reporter_id)
);
CREATE TABLE IF NOT EXISTS community_moderation (
 id INTEGER PRIMARY KEY, post_id INTEGER NOT NULL REFERENCES community_posts(id),
 actor_id INTEGER NOT NULL REFERENCES users(id),
 action TEXT NOT NULL CHECK(action IN ('hide','show','review')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
