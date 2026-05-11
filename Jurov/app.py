from flask import Flask, render_template, jsonify
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from dotenv import load_dotenv
import os
from datetime import timedelta

load_dotenv()

# Импорт Blueprint'ов
from Controllers.auth_controller import auth_bp
from Controllers.athlete_controller import athlete_bp
from Controllers.coach_controller import coach_bp
from Controllers.schedule_controller import schedule_bp
from Controllers.attendance_controller import attendance_bp
from Controllers.subscription_controller import subscription_bp
from Controllers.competition_controller import competition_bp
from Controllers.admin_controller import admin_bp

# Импорт БД
from Connection.db_connection import test_connection

# Инициализация приложения
app = Flask(__name__, static_folder='Static', static_url_path='/static', template_folder='templates')

# Конфигурация
app.config['JWT_SECRET_KEY'] = 'super-secret-key-change-in-production'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

# Инициализация расширений
jwt = JWTManager(app)
CORS(app)

# Регистрация Blueprint'ов
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(athlete_bp, url_prefix='/athletes')
app.register_blueprint(coach_bp, url_prefix='/coach')
app.register_blueprint(schedule_bp, url_prefix='/schedule')
app.register_blueprint(attendance_bp, url_prefix='/attendance')
app.register_blueprint(subscription_bp, url_prefix='/subscriptions')
app.register_blueprint(competition_bp, url_prefix='/competitions')
app.register_blueprint(admin_bp, url_prefix='/admin')

# ============ ВАЖНО: ИСПОЛЬЗУЙТЕ render_template ============
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/register')
def register_page():
    return render_template('register.html')

@app.route('/dashboard')
def dashboard_page():
    return render_template('dashboard.html')

@app.route('/schedule')
def schedule_page():
    return render_template('schedule.html')

@app.route('/manage_athletes')
def manage_athletes_page():
    return render_template('manage_athletes.html')

# Тренер редактирует расписание
@app.route('/coach_schedule')
def coach_schedule_page():
    return render_template('coach_schedule.html')

# Админ управляет соревнованиями
@app.route('/admin_competitions')
def admin_competitions_page():
    return render_template('admin_competitions.html')

@app.route('/attendance')
def attendance_page():
    return render_template('attendance.html')

@app.route('/my_attendance')
def my_attendance_page():
    return render_template('my_attendance.html')

@app.route('/subscriptions')
def subscriptions_page():
    return render_template('subscriptions.html')

@app.route('/competitions')
def competitions_page():
    return render_template('competitions.html')

@app.route('/admin_panel')
def admin_panel_page():
    return render_template('admin_panel.html')

@app.route('/logout')
def logout():
    return render_template('index.html')
# ============================================================

# Обработчики ошибок
@jwt.unauthorized_loader
def unauthorized(response):
    return jsonify({'msg': 'Требуется авторизация'}), 401

# Запуск
if __name__ == '__main__':
    test_connection()
    app.run(debug=True, host='0.0.0.0', port=5000)