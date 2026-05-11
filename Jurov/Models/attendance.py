from peewee import *
from Connection.db_connection import db
from Models.schedule import TrainingSession
from Models.athlete import Athlete
from Models.user import User
from datetime import datetime


class Attendance(Model):
    id = AutoField()
    training_session = ForeignKeyField(TrainingSession, backref='attendances', on_delete='CASCADE')
    athlete = ForeignKeyField(Athlete, backref='attendances', on_delete='CASCADE')
    status = CharField(max_length=20, default='absent')
    marked_by = ForeignKeyField(User, backref='marked_attendances', on_delete='CASCADE')
    marked_at = DateTimeField(default=datetime.now)

    class Meta:
        database = db
        table_name = 'attendance'
        indexes = ((('training_session', 'athlete'), True),)