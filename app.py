import os
from flask import Flask
from config import Config
from models import db, User
from flask_login import LoginManager

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

with app.app_context():
    db.create_all()
    
    # Auto-migrate: try adding all new columns (ignores error if already exists)
    from sqlalchemy import text
    queries = [
        "ALTER TABLE movies ADD COLUMN duration INTEGER",
        "ALTER TABLE movies ADD COLUMN country VARCHAR(100)",
        "ALTER TABLE movies ADD COLUMN banner VARCHAR(255)",
        "ALTER TABLE movies ADD COLUMN is_featured BOOLEAN DEFAULT 0",
        "ALTER TABLE movies ADD COLUMN trailer_link VARCHAR(255)",
        "ALTER TABLE movies ADD COLUMN video_embed_code TEXT",
        "ALTER TABLE series ADD COLUMN trailer_link VARCHAR(255)"
    ]
    for q in queries:
        try:
            db.session.execute(text(q))
            db.session.commit()
        except Exception:
            db.session.rollback()

    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(username='admin', role='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()

login_manager = LoginManager(app)
login_manager.login_view = 'main.login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Import and register blueprints
from routes import main_bp
from admin_routes import admin_bp

app.register_blueprint(main_bp)
app.register_blueprint(admin_bp, url_prefix='/admin')

if __name__ == '__main__':
    app.run(debug=True)
