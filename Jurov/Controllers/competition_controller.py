from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from Models.competition import Competition
from Models.user import User
from datetime import date

competition_bp = Blueprint('competition', __name__)


def is_admin():
    user_id = get_jwt_identity()
    user = User.find_by_id(user_id)
    return user and user.role_id == 1


@competition_bp.route('/', methods=['GET'])
def get_competitions():
    """Получение списка соревнований (доступно всем)"""
    comps = Competition.select().order_by(Competition.start_date.desc())
    return jsonify([{
        'id': c.id,
        'name': c.name,
        'location': c.location,
        'start_date': str(c.start_date),
        'end_date': str(c.end_date)
    } for c in comps]), 200


@competition_bp.route('/', methods=['POST'])
@jwt_required()
def add_competition():
    """Добавление соревнования (только админ)"""
    if not is_admin():
        return jsonify({'msg': 'Требуются права администратора'}), 403

    data = request.get_json()

    if not data.get('name') or not data.get('start_date') or not data.get('end_date'):
        return jsonify({'msg': 'Заполните все обязательные поля'}), 400

    comp = Competition.create(
        name=data['name'],
        sport_type='Единоборства',
        location=data.get('location'),
        start_date=data['start_date'],
        end_date=data['end_date']
    )

    return jsonify({'id': comp.id, 'msg': 'Соревнование создано'}), 201


@competition_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_competition(id):
    """Удаление соревнования (только админ)"""
    if not is_admin():
        return jsonify({'msg': 'Требуются права администратора'}), 403

    comp = Competition.get_or_none(Competition.id == id)
    if not comp:
        return jsonify({'msg': 'Соревнование не найдено'}), 404

    comp.delete_instance()
    return jsonify({'msg': 'Соревнование удалено'}), 200