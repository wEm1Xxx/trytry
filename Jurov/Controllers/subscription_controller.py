from flask import Blueprint, jsonify
from Models.subscription import SubscriptionType

subscription_bp = Blueprint('subscription', __name__)

@subscription_bp.route('/types', methods=['GET'])
def get_types():
    types = SubscriptionType.select()
    return jsonify([{'id': t.id, 'name': t.name, 'price': float(t.price)} for t in types]), 200