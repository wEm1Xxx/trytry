from peewee import *
from Connection.db_connection import db
from Models.user import User
from Models.group import Group
from datetime import date


class Athlete(Model):
    id = AutoField()
    user = ForeignKeyField(User, unique=True, on_delete='CASCADE')
    group = ForeignKeyField(Group, null=True, on_delete='SET NULL')
    rank = CharField(max_length=50, null=True)
    weight_kg = DecimalField(max_digits=5, decimal_places=2, null=True)
    joined_at = DateField(null=True)

    class Meta:
        database = db
        table_name = 'athletes'

    @classmethod
    def find_by_user_id(cls, user_id):
        try:
            return cls.get(cls.user_id == user_id)
        except:
            return None

    @classmethod
    def find_by_group(cls, group_id):
        return list(cls.select().where(cls.group_id == group_id))

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user.get_full_name() if self.user else None,
            'group_id': self.group_id,
            'group_name': self.group.name if self.group else None,
            'rank': self.rank,
            'weight_kg': float(self.weight_kg) if self.weight_kg else None,
            'joined_at': str(self.joined_at) if self.joined_at else None
        }