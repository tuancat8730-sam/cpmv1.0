# Generated from CPM 1.0 schema (admindocs). Table names match Django 1.4 defaults.
from django.db import models


class Labour_Costs(models.Model):
    id = models.AutoField(primary_key=True)
    labourID = models.CharField(max_length=5, null=True, blank=True)
    labourType = models.CharField(max_length=50, null=True, blank=True)
    unit = models.CharField(max_length=20, null=True, blank=True)
    price = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    estimateOnly = models.BooleanField(default=False)
    notes = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'labour_labour_costs'

