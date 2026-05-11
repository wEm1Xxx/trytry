from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from Models.user import User
from Models.athlete import Athlete
from Models.group import Group
from Models.coach import Coach

athlete_bp = Blueprint('athlete', __name__)


def is_coach():
    user_id = get_jwt_identity()
    user = User.find_by_id(user_id)
    return user and user.role_id == 2


@athlete_bp.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    user_id = get_jwt_identity()
    athlete = Athlete.find_by_user_id(user_id)
    if not athlete:
        return jsonify({'msg': 'Athlete profile not found'}), 404
    return jsonify(athlete.to_dict()), 200


@athlete_bp.route('/available', methods=['GET'])
@jwt_required()
def get_available_athletes():
    """Спортсмены без группы"""
    if not is_coach():
        return jsonify({'msg': 'Доступ только для тренеров'}), 403

    athletes = Athlete.select().where(Athlete.group_id.is_null())
    return jsonify([a.to_dict() for a in athletes]), 200


@athlete_bp.route('/by_group/<int:group_id>', methods=['GET'])
@jwt_required()
def get_athletes_by_group(group_id):
    """Спортсмены в группе"""
    if not is_coach():
        return jsonify({'msg': 'Доступ только для тренеров'}), 403

    # Проверка, что группа принадлежит тренеру
    user_id = get_jwt_identity()
    coach = Coach.find_by_user_id(user_id)
    group = Group.get_or_none(Group.id == group_id)

    if not group or group.coach_id != coach.id:
        return jsonify({'msg': 'Доступ запрещён'}), 403

    athletes = Athlete.select().where(Athlete.group_id == group_id)
    return jsonify([a.to_dict() for a in athletes]), 200


@athlete_bp.route('/add_to_group', methods=['POST'])
@jwt_required()
def add_athlete_to_group():
    """Добавить спортсмена в группу"""
    if not is_coach():
        return jsonify({'msg': 'Доступ только для тренеров'}), 403

    data = request.get_json()
    athlete_id = data.get('athlete_id')
    group_id = data.get('group_id')

    if not athlete_id or not group_id:
        return jsonify({'msg': 'Необходимо указать athlete_id и group_id'}), 400

    # Проверка прав на группу
    user_id = get_jwt_identity()
    coach = Coach.find_by_user_id(user_id)
    group = Group.get_or_none(Group.id == group_id)

    if not group or group.coach_id != coach.id:
        return jsonify({'msg': 'Доступ запрещён'}), 403

    athlete = Athlete.get_or_none(Athlete.id == athlete_id)
    if not athlete:
        return jsonify({'msg': 'Спортсмен не найден'}), 404

    athlete.group_id = group_id
    athlete.save()

    return jsonify({'msg': 'Спортсмен добавлен в группу'}), 200


@athlete_bp.route('/remove_from_group/<int:athlete_id>', methods=['DELETE'])
@jwt_required()
def remove_athlete_from_group(athlete_id):
    """Удалить спортсмена из группы"""
    if not is_coach():
        return jsonify({'msg': 'Доступ только для тренеров'}), 403

    user_id = get_jwt_identity()
    coach = Coach.find_by_user_id(user_id)

    athlete = Athlete.get_or_none(Athlete.id == athlete_id)
    if not athlete:
        return jsonify({'msg': 'Спортсмен не найден'}), 404

    # Проверка, что спортсмен в группе тренера
    if athlete.group and athlete.group.coach_id != coach.id:
        return jsonify({'msg': 'Доступ запрещён'}), 403

    athlete.group_id = None
    athlete.save()

    return jsonify({'msg': 'Спортсмен удалён из группы'}), 200