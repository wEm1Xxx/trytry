from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from Models.schedule import Schedule, TrainingSession
from Models.group import Group
from Models.user import User
from Models.coach import Coach
from datetime import date, timedelta
import logging

schedule_bp = Blueprint('schedule', __name__)
logging.basicConfig(level=logging.INFO)


def is_admin_or_coach():
    user_id = get_jwt_identity()
    user = User.find_by_id(user_id)
    return user and user.role_id in (1, 2)


def _get_weekday_name(weekday):
    days = ['', 'Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']
    return days[weekday] if 1 <= weekday <= 7 else str(weekday)


@schedule_bp.route('/', methods=['GET'])
def get_schedule():
    schedules = Schedule.select()
    return jsonify([s.to_dict() for s in schedules]), 200


@schedule_bp.route('/', methods=['POST'])
@jwt_required()
def add_schedule():
    if not is_admin_or_coach():
        return jsonify({'msg': 'Доступ запрещён'}), 403

    data = request.get_json()

    if not data.get('group_id'):
        return jsonify({'msg': 'Укажите ID группы'}), 400

    group = Group.get_or_none(Group.id == data['group_id'])
    if not group:
        return jsonify({'msg': 'Группа не найдена'}), 404

    user_id = get_jwt_identity()
    user = User.find_by_id(user_id)
    coach = Coach.get_or_none(Coach.user_id == user_id)

    if user.role_id != 1:
        if not coach or group.coach_id != coach.id:
            return jsonify({'msg': 'Доступ запрещён'}), 403

    if not data.get('weekday') or not 1 <= data['weekday'] <= 7:
        return jsonify({'msg': 'Укажите корректный день недели (1-7)'}), 400
    if not data.get('start_time') or not data.get('end_time'):
        return jsonify({'msg': 'Укажите время начала и окончания'}), 400

    schedule = Schedule.create(
        group_id=group.id,
        weekday=data['weekday'],
        start_time=data['start_time'],
        end_time=data['end_time'],
        room=data.get('room')
    )

    return jsonify(schedule.to_dict()), 201


@schedule_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_schedule(id):
    if not is_admin_or_coach():
        return jsonify({'msg': 'Доступ запрещён'}), 403

    schedule = Schedule.get_or_none(Schedule.id == id)
    if not schedule:
        return jsonify({'msg': 'Расписание не найдено'}), 404

    user_id = get_jwt_identity()
    user = User.find_by_id(user_id)
    coach = Coach.get_or_none(Coach.user_id == user_id)

    if user.role_id != 1:
        if not coach or schedule.group.coach_id != coach.id:
            return jsonify({'msg': 'Доступ запрещён'}), 403

    schedule.delete_instance()
    return jsonify({'msg': 'Расписание удалено'}), 200


@schedule_bp.route('/generate_sessions', methods=['POST'])
@jwt_required()
def generate_sessions():
    if not is_admin_or_coach():
        return jsonify({'msg': 'Доступ запрещён'}), 403

    try:
        data = request.get_json() or {}
    except:
        data = {}

    days = data.get('days', 7)

    try:
        days = int(days)
    except:
        days = 7

    if days > 90:
        days = 90

    user_id = get_jwt_identity()
    coach = Coach.get_or_none(Coach.user_id == user_id)
    if not coach:
        return jsonify({'msg': 'Профиль тренера не найден'}), 404

    schedules = Schedule.select().join(Group).where(Group.coach_id == coach.id)

    if schedules.count() == 0:
        return jsonify({'msg': 'Нет расписаний для генерации сессий. Сначала добавьте расписание!'}), 400

    start_date = date.today()
    end_date = start_date + timedelta(days=days)

    created_count = 0
    sessions_list = []

    for schedule in schedules:
        current_date = start_date
        while current_date <= end_date:
            if current_date.weekday() + 1 == schedule.weekday:
                session, created = TrainingSession.get_or_create(
                    schedule_id=schedule.id,
                    session_date=current_date,
                    defaults={'coach_id': coach.id}
                )
                if created:
                    created_count += 1
                    sessions_list.append({
                        'group_name': schedule.group.name,
                        'date': str(current_date),
                        'start_time': str(schedule.start_time),
                        'end_time': str(schedule.end_time)
                    })
            current_date += timedelta(days=1)

    return jsonify({
        'msg': f'Сгенерировано {created_count} тренировочных сессий на {days} дней',
        'count': created_count,
        'sessions': sessions_list,
        'total_schedules': schedules.count()
    }), 200


@schedule_bp.route('/groups', methods=['GET'])
@jwt_required()
def get_groups_for_schedule():
    user_id = get_jwt_identity()
    user = User.find_by_id(user_id)
    coach = Coach.get_or_none(Coach.user_id == user_id)

    if user.role_id == 1:
        groups = Group.select()
    else:
        if not coach:
            return jsonify([]), 200
        groups = Group.select().where(Group.coach_id == coach.id)

    return jsonify([{
        'id': g.id,
        'name': g.name,
        'sport_type': g.sport_type
    } for g in groups]), 200


@schedule_bp.route('/debug', methods=['GET'])
@jwt_required()
def debug_schedule():
    user_id = get_jwt_identity()
    user = User.find_by_id(user_id)
    coach = Coach.get_or_none(Coach.user_id == user_id)

    schedules = Schedule.select().join(Group).where(Group.coach_id == coach.id) if coach else []

    return jsonify({
        'user_id': user_id,
        'user_role': user.role_id if user else None,
        'coach_exists': coach is not None,
        'schedules_count': schedules.count(),
        'schedules': [{'id': s.id, 'group_name': s.group.name, 'weekday': s.weekday} for s in schedules]
    }), 200