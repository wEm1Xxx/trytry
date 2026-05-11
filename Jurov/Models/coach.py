from peewee import *
from Connection.db_connection import db
from Models.user import User


class Coach(Model):
    id = AutoField()
    user = ForeignKeyField(User, unique=True, on_delete='CASCADE')
    specialization = CharField(max_length=100, null=True)
    experience_years = IntegerField(default=0)
    bio = TextField(null=True)

    class Meta:
        database = db
        table_name = 'coaches'

    @classmethod
    def find_by_user_id(cls, user_id):
        try:
            return cls.get(cls.user_id == user_id)
        except:
            return None

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user.get_full_name() if self.user else None,
            'specialization': self.specialization,
            'experience_years': self.experience_years
        }