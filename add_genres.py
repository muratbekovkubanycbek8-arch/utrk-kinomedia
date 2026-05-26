# -*- coding: utf-8 -*-
from app import app, db
from models import Category

genres = [
    "💥 Боевик (Экшн)",
    "😂 Комедия",
    "🎭 Драма",
    "😱 Ужасы (Хоррор)",
    "🛸 Фантастика и Фэнтези",
    "🕵️‍♂️ Детектив",
    "💘 Мелодрама",
    "🧠 Триллер",
    "🏜️ Вестерн",
    "🎥 Документальное кино",
    "📜 Исторические / Байопики",
    "🌋 Фильм-катастрофа"
]

with app.app_context():
    # Clear existing categories (if they have no movies)
    for c in Category.query.all():
        if len(c.movies) == 0 and len(c.series) == 0:
            db.session.delete(c)
    db.session.commit()

    # Add new genres
    for g in genres:
        if not Category.query.filter_by(name=g).first():
            db.session.add(Category(name=g))
    db.session.commit()
    print("Categories updated successfully.")
