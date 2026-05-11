from peewee import *
from Connection.db_connection import db
from Models.athlete import Athlete
from Models.user import User
from datetime import datetime


class Competition(Model):
    id = AutoField()
    name = CharField(max_length=200)
    sport_type = CharField(max_length=50)
    location = CharField(max_length=200, null=True)
    start_date = DateField()
    end_date = DateField()
    created_at = DateTimeField(default=datetime.now)

    class Meta:
        database = db
        table_name = 'competitions'


class CompetitionResult(Model):
    id = AutoField()
    competition = ForeignKeyField(Competition, on_delete='CASCADE')
    athlete = ForeignKeyField(Athlete, on_delete='CASCADE')
    place = IntegerField(null=True)

    class Meta:
        database = db
        table_name = 'competition_results'