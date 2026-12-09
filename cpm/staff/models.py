# Generated from CPM 1.0 schema (admindocs). Table names match Django 1.4 defaults.
from django.db import models


class Employee(models.Model):
    id = models.AutoField(primary_key=True)
    firstName = models.CharField(max_length=40, null=True, blank=True)
    lastName = models.CharField(max_length=40, null=True, blank=True)
    address = models.CharField(max_length=100, null=True, blank=True)
    city = models.CharField(max_length=60, null=True, blank=True)
    postal_code = models.CharField(max_length=20, null=True, blank=True)
    province = models.CharField(max_length=20, null=True, blank=True)
    positionHeld = models.ForeignKey('staff.Position', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    canBeLead = models.BooleanField(default=False)
    phoneNumber = models.CharField(max_length=30, null=True, blank=True)
    cellNumber = models.CharField(max_length=30, null=True, blank=True)
    faxNumber = models.CharField(max_length=30, null=True, blank=True)
    email = models.EmailField(max_length=75, null=True, blank=True)
    sin = models.CharField(max_length=20, null=True, blank=True)
    drivers_license = models.CharField(max_length=20, null=True, blank=True)
    hireDate = models.DateField(null=True, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    currentlyEmployed = models.CharField(max_length=2, null=True, blank=True)

    class Meta:
        db_table = 'staff_employee'


class Position(models.Model):
    id = models.AutoField(primary_key=True)
    positionTitle = models.CharField(max_length=50, null=True, blank=True)

    class Meta:
        db_table = 'staff_position'

