from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from Models.user import User, Role
from Models.coach import Coach
from Models.athlete import Athlete
from datetime import timedelta

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    if User.find_by_username(data.get('username')):
        return jsonify({'msg': 'Username already exists'}), 400

    if User.find_by_email(data.get('email')):
        return jsonify({'msg': 'Email already exists'}), 400

    role_map = {'admin': 1, 'coach': 2, 'athlete': 3}
    role_id = role_map.get(data.get('role', 'athlete'), 3)

    user = User.create_user(
        username=data['username'],
        email=data['email'],
        password=data['password'],
        role_id=role_id,
        first_name=data.get('first_name'),
        last_name=data.get('last_name'),
        phone=data.get('phone')
    )

    if role_id == 2:
        Coach.create(user_id=user.id)
    elif role_id == 3:
        Athlete.create(user_id=user.id)

    return jsonify({'msg': 'User created', 'user': user.to_dict()}), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = User.find_by_username(username) or User.find_by_email(username)
    if not user or not user.check_password(password):
        return jsonify({'msg': 'Invalid credentials'}), 401

    token = create_access_token(identity=user.id, expires_delta=timedelta(hours=24))
    return jsonify({'access_token': token, 'user': user.to_dict()}), 200


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_me():
    user_id = get_jwt_identity()
    user = User.find_by_id(user_id)
    if not user:
        return jsonify({'msg': 'User not found'}), 404

    user_data = user.to_dict()
    user_data['role_name'] = user.get_role_name()

    return jsonify(user_data), 200