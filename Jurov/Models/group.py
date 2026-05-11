from peewee import *
from Connection.db_connection import db
from Models.coach import Coach
from datetime import datetime


class Group(Model):
    id = AutoField()
    name = CharField(max_length=100)
    coach = ForeignKeyField(Coach, on_delete='CASCADE')
    sport_type = CharField(max_length=50, default='Единоборства')
    max_athletes = IntegerField(default=20)
    created_at = DateTimeField(default=datetime.now)

    class Meta:
        database = db
        table_name = 'groups'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'coach_id': self.coach_id,
            'coach_name': self.coach.user.get_full_name() if self.coach and self.coach.user else None,
            'sport_type': self.sport_type,
            'max_athletes': self.max_athletes,
            'created_at': str(self.created_at) if self.created_at else None
        }