from flask import Blueprint, render_template, request, current_app, redirect, url_for, flash
from models import db, Movie, Series, Category, Season, Episode, User, WatchHistory
from flask_login import login_user, logout_user, current_user, login_required
from datetime import datetime

main_bp = Blueprint('main', __name__)

@main_bp.context_processor
def inject_categories():
    categories = Category.query.all()
    return dict(categories=categories)

@main_bp.route('/')
@main_bp.route('/home')
def home():
    query = request.args.get('q')
    category_id = request.args.get('category')
    country = request.args.get('country')
    
    categories = Category.query.all()
    
    featured_movies = Movie.query.filter_by(is_featured=True).order_by(db.func.random()).limit(3).all()
    
    # Process categories with filtering
    category_data = []
    for cat in categories:
        if category_id and str(cat.id) != str(category_id):
            continue
            
        m_query = Movie.query.filter_by(category_id=cat.id)
        s_query = Series.query.filter_by(category_id=cat.id)
        
        if country:
            m_query = m_query.filter_by(country=country)
            s_query = s_query.filter_by(country=country)
            
        if query:
            m_query = m_query.filter(Movie.title.ilike(f'%{query}%'))
            s_query = s_query.filter(Series.title.ilike(f'%{query}%'))
            
        movies = m_query.order_by(Movie.created_at.desc()).limit(20).all()
        series_list = s_query.order_by(Series.created_at.desc()).limit(20).all()
        
        if movies or series_list:
            category_data.append({
                'id': cat.id,
                'name': cat.name,
                'movies': movies,
                'series': series_list
            })
    
    # Continue watching
    continue_watching = []
    if current_user.is_authenticated:
        continue_watching = WatchHistory.query.filter_by(user_id=current_user.id).order_by(WatchHistory.watched_at.desc()).limit(10).all()
                
    return render_template('home.html', 
                           featured_movies=featured_movies if not query and not category_id else [], 
                           category_data=category_data,
                           continue_watching=continue_watching if not query and not category_id else [],
                           selected_country=country,
                           categories=categories,
                           is_search=bool(query or category_id))

@main_bp.route('/movie/<int:movie_id>')
def movie(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    
    # Track watch history
    if current_user.is_authenticated:
        history = WatchHistory.query.filter_by(user_id=current_user.id, movie_id=movie.id).first()
        if not history:
            history = WatchHistory(user_id=current_user.id, movie_id=movie.id)
            db.session.add(history)
        else:
            history.watched_at = datetime.utcnow()
        db.session.commit()
    
    recommendations = Movie.query.filter_by(category_id=movie.category_id)\
                                 .filter(Movie.id != movie.id)\
                                 .order_by(Movie.rating.desc())\
                                 .limit(6).all()
    return render_template('movie.html', movie=movie, recommendations=recommendations)

@main_bp.route('/series/<int:series_id>')
def series(series_id):
    series_obj = Series.query.get_or_404(series_id)
    recommendations = Series.query.filter_by(category_id=series_obj.category_id)\
                                  .filter(Series.id != series_obj.id)\
                                  .order_by(Series.rating.desc())\
                                  .limit(6).all()
    return render_template('series.html', series=series_obj, recommendations=recommendations)

@main_bp.route('/watch/episode/<int:episode_id>')
def watch_episode(episode_id):
    episode = Episode.query.get_or_404(episode_id)
    
    if current_user.is_authenticated:
        history = WatchHistory.query.filter_by(user_id=current_user.id, episode_id=episode.id).first()
        if not history:
            history = WatchHistory(user_id=current_user.id, episode_id=episode.id)
            db.session.add(history)
        else:
            history.watched_at = datetime.utcnow()
        db.session.commit()
        
    return render_template('watch_episode.html', episode=episode)

@main_bp.route('/watch/movie/<int:movie_id>')
def watch_movie(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    
    if current_user.is_authenticated:
        history = WatchHistory.query.filter_by(user_id=current_user.id, movie_id=movie.id).first()
        if not history:
            history = WatchHistory(user_id=current_user.id, movie_id=movie.id)
            db.session.add(history)
        else:
            history.watched_at = datetime.utcnow()
        db.session.commit()
        
    return render_template('watch_movie.html', movie=movie)

@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('admin.dashboard' if user.role == 'admin' else 'main.home'))
        else:
            flash('Login Unsuccessful. Please check username and password', 'danger')
    return render_template('login.html')

@main_bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('main.home'))
