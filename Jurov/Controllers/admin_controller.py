from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from Models.user import User

admin_bp = Blueprint('admin', __name__)


def is_admin():
    user_id = get_jwt_identity()
    user = User.find_by_id(user_id)
    return user and user.role_id == 1


@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    """Список всех пользователей (только для админа)"""
    if not is_admin():
        return jsonify({'msg': 'Доступ только для администратора'}), 403

    users = User.select()
    return jsonify([u.to_dict() for u in users]), 200