from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='user') # 'admin' or 'user'
    
    # Relationships
    watch_history = db.relationship('WatchHistory', backref='user', lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    movies = db.relationship('Movie', backref='category', lazy=True)
    series = db.relationship('Series', backref='category', lazy=True)

class Movie(db.Model):
    __tablename__ = 'movies'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    
    year = db.Column(db.Integer)
    rating = db.Column(db.Float)
    duration = db.Column(db.Integer) # in minutes
    country = db.Column(db.String(100))
    is_featured = db.Column(db.Boolean, default=False)
    
    poster = db.Column(db.String(255))
    banner = db.Column(db.String(255))
    
    trailer_link = db.Column(db.String(255))
    video_embed_code = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    watch_history = db.relationship('WatchHistory', backref='movie', lazy=True, cascade="all, delete-orphan")

class Series(db.Model):
    __tablename__ = 'series'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    
    year = db.Column(db.Integer)
    rating = db.Column(db.Float)
    country = db.Column(db.String(100))
    is_featured = db.Column(db.Boolean, default=False)
    
    poster = db.Column(db.String(255))
    banner = db.Column(db.String(255))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    trailer_link = db.Column(db.String(255))
    
    seasons = db.relationship('Season', backref='series', lazy=True, cascade="all, delete-orphan")

class Season(db.Model):
    __tablename__ = 'seasons'
    id = db.Column(db.Integer, primary_key=True)
    series_id = db.Column(db.Integer, db.ForeignKey('series.id'), nullable=False)
    season_number = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(200))
    
    episodes = db.relationship('Episode', backref='season', lazy=True, cascade="all, delete-orphan")

class Episode(db.Model):
    __tablename__ = 'episodes'
    id = db.Column(db.Integer, primary_key=True)
    season_id = db.Column(db.Integer, db.ForeignKey('seasons.id'), nullable=False)
    episode_number = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    thumbnail = db.Column(db.String(255))
    video_embed_code = db.Column(db.Text, nullable=False) # raw iframe code or link to VK
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    watch_history = db.relationship('WatchHistory', backref='episode', lazy=True, cascade="all, delete-orphan")

class WatchHistory(db.Model):
    __tablename__ = 'watch_history'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), nullable=True)
    episode_id = db.Column(db.Integer, db.ForeignKey('episodes.id'), nullable=True)
    watched_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @property
    def item_type(self):
        return 'movie' if self.movie_id else 'episode'
