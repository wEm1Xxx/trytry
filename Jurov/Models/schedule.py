from peewee import *
from Connection.db_connection import db
from Models.group import Group
from Models.coach import Coach
from datetime import datetime


class Schedule(Model):
    id = AutoField()
    group = ForeignKeyField(Group, on_delete='CASCADE')
    weekday = IntegerField()  # 1-7
    start_time = TimeField()
    end_time = TimeField()
    room = CharField(max_length=50, null=True)

    class Meta:
        database = db
        table_name = 'schedule'

    def to_dict(self):
        return {
            'id': self.id,
            'group_id': self.group_id,
            'group_name': self.group.name if self.group else None,
            'weekday': self.weekday,
            'start_time': str(self.start_time) if self.start_time else None,
            'end_time': str(self.end_time) if self.end_time else None,
            'room': self.room
        }


class TrainingSession(Model):
    id = AutoField()
    schedule = ForeignKeyField(Schedule, on_delete='CASCADE')
    session_date = DateField()
    coach = ForeignKeyField(Coach, on_delete='CASCADE')
    created_at = DateTimeField(default=datetime.now)

    class Meta:
        database = db
        table_name = 'training_sessions'
        indexes = ((('schedule', 'session_date'), True),)

    def to_dict(self):
        return {
            'id': self.id,
            'schedule_id': self.schedule_id,
            'group_name': self.schedule.group.name if self.schedule and self.schedule.group else None,
            'session_date': str(self.session_date),
            'start_time': str(self.schedule.start_time) if self.schedule else None,
            'end_time': str(self.schedule.end_time) if self.schedule else None,
            'room': self.schedule.room if self.schedule else None
        }

    def get_weekday_name(self):
        days = ['', 'Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']
        return days[self.weekday] if 1 <= self.weekday <= 7 else ''