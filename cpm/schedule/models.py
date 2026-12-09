# Generated from CPM 1.0 schema (admindocs). Table names match Django 1.4 defaults.
from django.db import models


class Recurring_Event(models.Model):
    id = models.AutoField(primary_key=True)
    rType = models.CharField(max_length=3, null=True, blank=True)
    dayOfMonth = models.CharField(max_length=3, null=True, blank=True)
    whichMonth = models.CharField(max_length=3, null=True, blank=True)
    colorCode = models.CharField(max_length=8, null=True, blank=True)
    notes = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'schedule_recurring_event'


class Route_Items(models.Model):
    id = models.AutoField(primary_key=True)
    routeID = models.ForeignKey('schedule.Route', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    scheduledWO = models.ForeignKey('schedule.Schedule_Item', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    position = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)

    class Meta:
        db_table = 'schedule_route_items'


class Route(models.Model):
    id = models.AutoField(primary_key=True)
    routeDate = models.DateField(null=True, blank=True)
    lead = models.ForeignKey('staff.Employee', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    take_copilot = models.BooleanField(default=False)
    copilot = models.CharField(max_length=150, null=True, blank=True)
    vehicle = models.ForeignKey('schedule.Vehicle', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    trailer = models.ForeignKey('schedule.Trailer', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')

    class Meta:
        db_table = 'schedule_route'


class Schedule_Item(models.Model):
    id = models.AutoField(primary_key=True)
    woID = models.ForeignKey('work_orders.Work_Order', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    start = models.DateTimeField(null=True, blank=True)
    end = models.DateTimeField(null=True, blank=True)
    numWorkers = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    leadWorker = models.ForeignKey('staff.Employee', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    isComplete = models.CharField(max_length=2, null=True, blank=True)
    isMisc = models.BooleanField(default=False)
    isRainDay = models.BooleanField(default=False)
    inARoute = models.BooleanField(default=False)
    recurringDetails = models.ForeignKey('schedule.Recurring_Event', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    colorCode = models.CharField(max_length=8, null=True, blank=True)
    allDay = models.BooleanField(default=False)
    notes = models.CharField(max_length=1000, null=True, blank=True)

    class Meta:
        db_table = 'schedule_schedule_item'


class Vehicle(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=256, null=True, blank=True)

    class Meta:
        db_table = 'schedule_vehicle'


class Trailer(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=256, null=True, blank=True)

    class Meta:
        db_table = 'schedule_trailer'


class Snow_Route(models.Model):
    id = models.AutoField(primary_key=True)
    year = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    hasChanged = models.BooleanField(default=False)

    class Meta:
        db_table = 'schedule_snow_route'


class Lawn_Route(models.Model):
    id = models.AutoField(primary_key=True)
    year = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    hasChanged = models.BooleanField(default=False)

    class Meta:
        db_table = 'schedule_lawn_route'

