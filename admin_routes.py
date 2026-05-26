import os
import secrets
from flask import Blueprint, render_template, url_for, flash, redirect, request, current_app, abort
from models import db, Movie, Series, Season, Episode, Category
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import re

admin_bp = Blueprint('admin', __name__)

def convert_vk_link_to_iframe(url):
    if not url: return ""
    if "<iframe" in url: return url
    
    # VK Video
    match_vk = re.search(r'video(-?\d+)_(\d+)', url)
    if match_vk:
        oid = match_vk.group(1)
        vid = match_vk.group(2)
        return f'<iframe src="https://vkvideo.ru/video_ext.php?oid={oid}&id={vid}&hd=2&autoplay=1" width="100%" height="100%" allow="autoplay; encrypted-media; fullscreen; picture-in-picture;" frameborder="0" allowfullscreen></iframe>'
        
    # YouTube (watch?v= or youtu.be/)
    match_yt = re.search(r'(?:youtube\.com/watch\?v=|youtu\.be/)([\w-]+)', url)
    if match_yt:
        vid = match_yt.group(1)
        return f'<iframe src="https://www.youtube.com/embed/{vid}?autoplay=1" width="100%" height="100%" allow="autoplay; encrypted-media; fullscreen" frameborder="0" allowfullscreen></iframe>'
        
    # If it's a raw HTTP link, just wrap it in an iframe
    if url.startswith("http"):
        return f'<iframe src="{url}" width="100%" height="100%" allow="autoplay; encrypted-media; fullscreen; picture-in-picture;" frameborder="0" allowfullscreen></iframe>'
        
    return url

def admin_required():
    if not current_user.is_authenticated or current_user.role != 'admin':
        abort(403)

def save_image(form_picture, subfolder=''):
    random_hex = secrets.token_hex(8)
    _, f_ext = os.path.splitext(form_picture.filename)
    picture_fn = random_hex + f_ext
    
    upload_path = current_app.config['UPLOAD_FOLDER']
    if subfolder:
        upload_path = os.path.join(upload_path, subfolder)
        os.makedirs(upload_path, exist_ok=True)
        
    picture_path = os.path.join(upload_path, picture_fn)
    form_picture.save(picture_path)
    
    if subfolder:
        return f"{subfolder}/{picture_fn}"
    return picture_fn

@admin_bp.route('/')
@login_required
def dashboard():
    admin_required()
    movies_count = Movie.query.count()
    series_count = Series.query.count()
    episodes_count = Episode.query.count()
    categories_count = Category.query.count()
    
    movies = Movie.query.order_by(Movie.created_at.desc()).limit(5).all()
    series = Series.query.order_by(Series.created_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html', 
                           movies_count=movies_count, series_count=series_count, 
                           episodes_count=episodes_count, categories_count=categories_count,
                           movies=movies, series=series)

# ============================
# CATEGORY CRUD
# ============================
@admin_bp.route('/categories')
@login_required
def categories():
    admin_required()
    categories = Category.query.all()
    return render_template('admin/categories.html', categories=categories)

@admin_bp.route('/category/new', methods=['GET', 'POST'])
@login_required
def new_category():
    admin_required()
    if request.method == 'POST':
        name = request.form.get('name')
        category = Category(name=name)
        db.session.add(category)
        db.session.commit()
        flash('Category added successfully!', 'success')
        return redirect(url_for('admin.categories'))
    return render_template('admin/category_form.html', title="New Category")

@admin_bp.route('/category/<int:category_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_category(category_id):
    admin_required()
    category = Category.query.get_or_404(category_id)
    if request.method == 'POST':
        category.name = request.form.get('name')
        db.session.commit()
        flash('Category updated successfully!', 'success')
        return redirect(url_for('admin.categories'))
    return render_template('admin/category_form.html', category=category, title="Edit Category")

@admin_bp.route('/category/<int:category_id>/delete', methods=['POST'])
@login_required
def delete_category(category_id):
    admin_required()
    category = Category.query.get_or_404(category_id)
    db.session.delete(category)
    db.session.commit()
    flash('Category deleted!', 'success')
    return redirect(url_for('admin.categories'))

# ============================
# MOVIE CRUD
# ============================
@admin_bp.route('/movies')
@login_required
def movies():
    admin_required()
    movies = Movie.query.order_by(Movie.created_at.desc()).all()
    return render_template('admin/movies.html', movies=movies)

@admin_bp.route('/movie/new', methods=['GET', 'POST'])
@login_required
def new_movie():
    admin_required()
    categories = Category.query.all()
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        category_id = request.form.get('category_id')
        year = request.form.get('year')
        rating = request.form.get('rating')
        duration = request.form.get('duration')
        country = request.form.get('country')
        trailer_link = request.form.get('trailer_link')
        video_embed_code = convert_vk_link_to_iframe(request.form.get('video_embed_code'))
        is_featured = 'is_featured' in request.form
        
        poster_url = request.form.get('poster')
        banner_url = request.form.get('banner')
                
        movie = Movie(title=title, description=description, category_id=category_id, 
                      year=year, rating=rating, duration=duration, country=country, is_featured=is_featured,
                      trailer_link=trailer_link, video_embed_code=video_embed_code,
                      poster=poster_url, banner=banner_url)
        db.session.add(movie)
        db.session.commit()
        flash('Movie added successfully!', 'success')
        return redirect(url_for('admin.movies'))
        
    return render_template('admin/movie_form.html', categories=categories, title="New Movie")

@admin_bp.route('/movie/<int:movie_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_movie(movie_id):
    admin_required()
    movie = Movie.query.get_or_404(movie_id)
    categories = Category.query.all()
    if request.method == 'POST':
        movie.title = request.form.get('title')
        movie.description = request.form.get('description')
        movie.category_id = request.form.get('category_id')
        movie.year = request.form.get('year')
        movie.rating = request.form.get('rating')
        movie.duration = request.form.get('duration')
        movie.country = request.form.get('country')
        movie.trailer_link = request.form.get('trailer_link')
        movie.video_embed_code = convert_vk_link_to_iframe(request.form.get('video_embed_code'))
        movie.is_featured = 'is_featured' in request.form
        
        if request.form.get('poster'):
            movie.poster = request.form.get('poster')
        if request.form.get('banner'):
            movie.banner = request.form.get('banner')
                
        db.session.commit()
        flash('Movie updated successfully!', 'success')
        return redirect(url_for('admin.movies'))
        
    return render_template('admin/movie_form.html', categories=categories, movie=movie, title="Edit Movie")

@admin_bp.route('/movie/<int:movie_id>/delete', methods=['POST'])
@login_required
def delete_movie(movie_id):
    admin_required()
    movie = Movie.query.get_or_404(movie_id)
    db.session.delete(movie)
    db.session.commit()
    flash('Movie deleted!', 'success')
    return redirect(url_for('admin.movies'))

# ============================
# SERIES CRUD
# ============================
@admin_bp.route('/series')
@login_required
def series_list():
    admin_required()
    series = Series.query.order_by(Series.created_at.desc()).all()
    return render_template('admin/series_list.html', series_list=series)

@admin_bp.route('/series/new', methods=['GET', 'POST'])
@login_required
def new_series():
    admin_required()
    categories = Category.query.all()
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        category_id = request.form.get('category_id')
        year = request.form.get('year')
        rating = request.form.get('rating')
        country = request.form.get('country')
        trailer_link = request.form.get('trailer_link')
        is_featured = 'is_featured' in request.form
        
        poster_url = request.form.get('poster')
        banner_url = request.form.get('banner')
                
        new_s = Series(title=title, description=description, category_id=category_id, 
                      year=year, rating=rating, country=country, is_featured=is_featured,
                      poster=poster_url, banner=banner_url, trailer_link=trailer_link)
        db.session.add(new_s)
        db.session.flush() # get new_s.id
        
        # handle episodes
        ep_nums = request.form.getlist('episode_number[]')
        ep_titles = request.form.getlist('episode_title[]')
        ep_posters = request.form.getlist('episode_poster[]')
        ep_videos = request.form.getlist('episode_video[]')
        
        if ep_nums:
            season = Season(series_id=new_s.id, season_number=1, title="1 Сезон")
            db.session.add(season)
            db.session.flush()
            
            for i in range(len(ep_nums)):
                e_num = ep_nums[i]
                e_title = ep_titles[i] if i < len(ep_titles) and ep_titles[i] else f"Серия {e_num}"
                e_poster = ep_posters[i] if i < len(ep_posters) else ""
                e_video = convert_vk_link_to_iframe(ep_videos[i]) if i < len(ep_videos) else ""
                
                new_ep = Episode(season_id=season.id, episode_number=e_num, title=e_title, 
                                 thumbnail=e_poster, video_embed_code=e_video)
                db.session.add(new_ep)

        db.session.commit()
        flash('Series added successfully!', 'success')
        return redirect(url_for('admin.series_list'))
        
    return render_template('admin/series_form.html', categories=categories, title="New Series")

@admin_bp.route('/series/<int:series_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_series(series_id):
    admin_required()
    series = Series.query.get_or_404(series_id)
    categories = Category.query.all()
    
    season1 = Season.query.filter_by(series_id=series.id, season_number=1).first()
    episodes = season1.episodes if season1 else []
    
    if request.method == 'POST':
        series.title = request.form.get('title')
        series.description = request.form.get('description')
        series.category_id = request.form.get('category_id')
        series.year = request.form.get('year')
        series.rating = request.form.get('rating')
        series.country = request.form.get('country')
        series.trailer_link = request.form.get('trailer_link')
        series.is_featured = 'is_featured' in request.form
        
        if request.form.get('poster'):
            series.poster = request.form.get('poster')
        if request.form.get('banner'):
            series.banner = request.form.get('banner')
            
        ep_ids = request.form.getlist('episode_id[]')
        ep_nums = request.form.getlist('episode_number[]')
        ep_titles = request.form.getlist('episode_title[]')
        ep_posters = request.form.getlist('episode_poster[]')
        ep_videos = request.form.getlist('episode_video[]')
        
        if ep_nums or ep_ids:
            if not season1:
                season1 = Season(series_id=series.id, season_number=1, title="1 Сезон")
                db.session.add(season1)
                db.session.flush()
                
            existing_ep_ids = [ep.id for ep in season1.episodes] if season1.episodes else []
            submitted_ids = []
            
            for i in range(len(ep_nums)):
                e_id_val = ep_ids[i] if i < len(ep_ids) else "new"
                e_num = ep_nums[i]
                e_title = ep_titles[i] if i < len(ep_titles) and ep_titles[i] else f"Серия {e_num}"
                e_poster = ep_posters[i] if i < len(ep_posters) else ""
                e_video = convert_vk_link_to_iframe(ep_videos[i]) if i < len(ep_videos) else ""
                
                if e_id_val != "new" and e_id_val.isdigit():
                    e_id_int = int(e_id_val)
                    submitted_ids.append(e_id_int)
                    ep = Episode.query.get(e_id_int)
                    if ep:
                        ep.episode_number = e_num
                        ep.title = e_title
                        ep.thumbnail = e_poster
                        ep.video_embed_code = e_video
                else:
                    new_ep = Episode(season_id=season1.id, episode_number=e_num, title=e_title, 
                                     thumbnail=e_poster, video_embed_code=e_video)
                    db.session.add(new_ep)
            
            for ex_id in existing_ep_ids:
                if ex_id not in submitted_ids:
                    ep_to_del = Episode.query.get(ex_id)
                    if ep_to_del:
                        db.session.delete(ep_to_del)
                
        db.session.commit()
        flash('Series updated successfully!', 'success')
        return redirect(url_for('admin.series_list'))
        
    episodes.sort(key=lambda x: x.episode_number)
    return render_template('admin/series_form.html', categories=categories, series=series, episodes=episodes, title="Edit Series")

@admin_bp.route('/series/<int:series_id>/delete', methods=['POST'])
@login_required
def delete_series(series_id):
    admin_required()
    series = Series.query.get_or_404(series_id)
    db.session.delete(series)
    db.session.commit()
    flash('Series deleted!', 'success')
    return redirect(url_for('admin.series_list'))

# ============================
# SEASON CRUD
# ============================
@admin_bp.route('/series/<int:series_id>/seasons')
@login_required
def seasons(series_id):
    admin_required()
    series = Series.query.get_or_404(series_id)
    return render_template('admin/seasons.html', series=series)

@admin_bp.route('/series/<int:series_id>/season/new', methods=['GET', 'POST'])
@login_required
def new_season(series_id):
    admin_required()
    series = Series.query.get_or_404(series_id)
    if request.method == 'POST':
        season_number = request.form.get('season_number')
        title = request.form.get('title')
        
        season = Season(series_id=series_id, season_number=season_number, title=title)
        db.session.add(season)
        db.session.commit()
        flash('Season added!', 'success')
        return redirect(url_for('admin.seasons', series_id=series_id))
    
    return render_template('admin/season_form.html', series=series, title="New Season")

@admin_bp.route('/season/<int:season_id>/delete', methods=['POST'])
@login_required
def delete_season(season_id):
    admin_required()
    season = Season.query.get_or_404(season_id)
    series_id = season.series_id
    db.session.delete(season)
    db.session.commit()
    flash('Season deleted!', 'success')
    return redirect(url_for('admin.seasons', series_id=series_id))

# ============================
# EPISODE CRUD
# ============================
@admin_bp.route('/season/<int:season_id>/episodes')
@login_required
def episodes(season_id):
    admin_required()
    season = Season.query.get_or_404(season_id)
    return render_template('admin/episodes.html', season=season)

@admin_bp.route('/season/<int:season_id>/episode/new', methods=['GET', 'POST'])
@login_required
def new_episode(season_id):
    admin_required()
    season = Season.query.get_or_404(season_id)
    if request.method == 'POST':
        episode_number = request.form.get('episode_number')
        title = request.form.get('title')
        description = request.form.get('description')
        video_embed_code = convert_vk_link_to_iframe(request.form.get('video_embed_code'))
        
        thumbnail_url = request.form.get('thumbnail')
        
        episode = Episode(season_id=season_id, episode_number=episode_number, title=title, 
                          description=description, video_embed_code=video_embed_code, thumbnail=thumbnail_url)
        db.session.add(episode)
        db.session.commit()
        flash('Episode added!', 'success')
        return redirect(url_for('admin.episodes', season_id=season_id))
    
    return render_template('admin/episode_form.html', season=season, title="New Episode")

@admin_bp.route('/episode/<int:episode_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_episode(episode_id):
    admin_required()
    episode = Episode.query.get_or_404(episode_id)
    if request.method == 'POST':
        episode.episode_number = request.form.get('episode_number')
        episode.title = request.form.get('title')
        episode.description = request.form.get('description')
        episode.video_embed_code = convert_vk_link_to_iframe(request.form.get('video_embed_code'))
        
        if request.form.get('thumbnail'):
            episode.thumbnail = request.form.get('thumbnail')
            
        db.session.commit()
        flash('Episode updated!', 'success')
        return redirect(url_for('admin.episodes', season_id=episode.season_id))
        
    return render_template('admin/episode_form.html', season=episode.season, episode=episode, title="Edit Episode")

@admin_bp.route('/episode/<int:episode_id>/delete', methods=['POST'])
@login_required
def delete_episode(episode_id):
    admin_required()
    episode = Episode.query.get_or_404(episode_id)
    season_id = episode.season_id
    db.session.delete(episode)
    db.session.commit()
    flash('Episode deleted!', 'success')
    return redirect(url_for('admin.episodes', season_id=season_id))
