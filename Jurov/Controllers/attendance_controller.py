from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from Models.user import User
from Models.coach import Coach
from Models.group import Group
from Models.athlete import Athlete
from Models.schedule import Schedule, TrainingSession
from Models.attendance import Attendance
from datetime import date
import traceback

attendance_bp = Blueprint('attendance', __name__)


def get_current_coach():
    try:
        user_id = get_jwt_identity()
        user = User.find_by_id(user_id)
        if not user or user.role_id != 2:
            return None
        return Coach.find_by_user_id(user_id)
    except Exception as e:
        print(f"Ошибка get_current_coach: {e}")
        return None


@attendance_bp.route('/session', methods=['GET'])
@jwt_required()
def get_session():
    try:
        coach = get_current_coach()
        if not coach:
            return jsonify({'msg': 'Доступ только для тренеров'}), 403

        group_id = request.args.get('group_id', type=int)
        session_date_str = request.args.get('session_date')

        if not group_id or not session_date_str:
            return jsonify({'msg': 'Необходимо указать group_id и session_date'}), 400

        try:
            session_date = date.fromisoformat(session_date_str)
        except ValueError:
            return jsonify({'msg': 'Неверный формат даты. Используйте YYYY-MM-DD'}), 400

        group = Group.get_or_none(Group.id == group_id)
        if not group:
            return jsonify({'msg': 'Группа не найдена'}), 404

        if group.coach_id != coach.id:
            return jsonify({'msg': 'Доступ запрещён'}), 403

        schedule = Schedule.get_or_none(Schedule.group_id == group_id)
        if not schedule:
            return jsonify({'msg': 'У группы нет расписания. Сначала добавьте расписание!'}), 404

        if session_date.weekday() + 1 != schedule.weekday:
            days_ru = ['', 'Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
            return jsonify({
                               'msg': f'В выбранную дату ({session_date_str}) нет тренировки. Тренировки проходят по {days_ru[schedule.weekday]}'}), 400

        session, created = TrainingSession.get_or_create(
            schedule_id=schedule.id,
            session_date=session_date,
            defaults={'coach_id': coach.id}
        )

        athletes = Athlete.select().where(Athlete.group_id == group_id)

        status_dict = {}
        for att in Attendance.select().where(Attendance.training_session_id == session.id):
            status_dict[att.athlete_id] = att.status

        athletes_data = []
        for athlete in athletes:
            status = status_dict.get(athlete.id, 'absent')
            athletes_data.append({
                'athlete_id': athlete.id,
                'athlete_name': athlete.user.get_full_name() if athlete.user else f"Спортсмен {athlete.id}",
                'rank': athlete.rank,
                'status': status,
                'is_present': status == 'present'
            })

        return jsonify({
            'session_id': session.id,
            'athletes': athletes_data
        }), 200

    except Exception as e:
        print(f"Ошибка в get_session: {e}")
        traceback.print_exc()
        return jsonify({'msg': f'Внутренняя ошибка сервера: {str(e)}'}), 500


@attendance_bp.route('/save', methods=['POST'])
@jwt_required()
def save_attendance():
    try:
        coach = get_current_coach()
        if not coach:
            return jsonify({'msg': 'Доступ только для тренеров'}), 403

        data = request.get_json()
        if not data:
            return jsonify({'msg': 'Нет данных'}), 400

        session_id = data.get('session_id')
        athletes_data = data.get('athletes', [])

        if not session_id:
            return jsonify({'msg': 'Необходимо указать session_id'}), 400

        session = TrainingSession.get_or_none(TrainingSession.id == session_id)
        if not session:
            return jsonify({'msg': 'Сессия не найдена'}), 404

        if session.coach_id != coach.id:
            return jsonify({'msg': 'Доступ запрещён'}), 403

        saved_count = 0
        for athlete_info in athletes_data:
            athlete_id = athlete_info.get('athlete_id')
            status = athlete_info.get('status', 'absent')

            if not athlete_id:
                continue

            attendance, created = Attendance.get_or_create(
                training_session_id=session_id,
                athlete_id=athlete_id,
                defaults={
                    'status': status,
                    'marked_by_id': coach.user_id
                }
            )

            if not created:
                attendance.status = status
                attendance.marked_by_id = coach.user_id
                attendance.save()

            saved_count += 1

        return jsonify({
            'msg': f'Посещаемость сохранена для {saved_count} спортсменов',
            'saved_count': saved_count
        }), 200

    except Exception as e:
        print(f"Ошибка в save_attendance: {e}")
        traceback.print_exc()
        return jsonify({'msg': f'Внутренняя ошибка сервера: {str(e)}'}), 500


@attendance_bp.route('/athlete/<int:athlete_id>', methods=['GET'])
@jwt_required()
def get_athlete_attendance(athlete_id):
    try:
        user_id = get_jwt_identity()
        user = User.find_by_id(user_id)

        athlete = Athlete.get_or_none(Athlete.id == athlete_id)
        if not athlete:
            return jsonify({'msg': 'Спортсмен не найден'}), 404

        if user.role_id != 1 and athlete.user_id != user_id:
            return jsonify({'msg': 'Доступ запрещён'}), 403

        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')

        query = (Attendance
                 .select()
                 .join(TrainingSession)
                 .where(Attendance.athlete_id == athlete_id))

        if start_date:
            query = query.where(TrainingSession.session_date >= date.fromisoformat(start_date))
        if end_date:
            query = query.where(TrainingSession.session_date <= date.fromisoformat(end_date))

        query = query.order_by(TrainingSession.session_date.desc())

        result = []
        for att in query:
            result.append({
                'id': att.id,
                'session_date': str(att.training_session.session_date),
                'group_name': att.training_session.schedule.group.name,
                'status': att.status,
                'marked_at': str(att.marked_at) if att.marked_at else None
            })

        return jsonify(result), 200

    except Exception as e:
        print(f"Ошибка: {e}")
        traceback.print_exc()
        return jsonify({'msg': str(e)}), 500