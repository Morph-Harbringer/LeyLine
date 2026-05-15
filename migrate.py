from app import app, db

with app.app_context():
    with db.engine.connect() as conn:
        conn.execute(db.text("ALTER TABLE tugas ADD COLUMN jam VARCHAR(5) DEFAULT '00:00'"))
        conn.commit()
    print("Berhasil!")