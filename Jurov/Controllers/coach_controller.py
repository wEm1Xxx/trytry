from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from Models.coach import Coach
from Models.group import Group
from Models.user import User

coach_bp = Blueprint('coach', __name__)


@coach_bp.route('/my_groups', methods=['GET'])
@jwt_required()
def my_groups():
    """Получение групп тренера"""
    user_id = get_jwt_identity()
    coach = Coach.get_or_none(Coach.user_id == user_id)

    if not coach:
        return jsonify({'msg': 'Профиль тренера не найден'}), 404

    groups = Group.select().where(Group.coach_id == coach.id)
    return jsonify([{
        'id': g.id,
        'name': g.name,
        'sport_type': g.sport_type,
        'max_athletes': g.max_athletes
    } for g in groups]), 200


@coach_bp.route('/create_group', methods=['POST'])
@jwt_required()
def create_group():
    """Создание группы тренером с выбором вида спорта"""
    user_id = get_jwt_identity()
    coach = Coach.get_or_none(Coach.user_id == user_id)

    if not coach:
        return jsonify({'msg': 'Профиль тренера не найден'}), 404

    data = request.get_json()

    if not data.get('name'):
        return jsonify({'msg': 'Укажите название группы'}), 400
    if not data.get('sport_type'):
        return jsonify({'msg': 'Укажите вид спорта'}), 400

    group = Group.create(
        name=data['name'],
        coach_id=coach.id,
        sport_type=data['sport_type'],
        max_athletes=data.get('max_athletes', 20)
    )

    return jsonify({
        'id': group.id,
        'name': group.name,
        'sport_type': group.sport_type,
        'msg': 'Группа создана'
    }), 201