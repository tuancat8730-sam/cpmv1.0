# Generated from CPM 1.0 schema (admindocs). Table names match Django 1.4 defaults.
from django.db import models


class Contact_Trade(models.Model):
    id = models.AutoField(primary_key=True)
    tradeDescription = models.CharField(max_length=60, null=True, blank=True)

    class Meta:
        db_table = 'contacts_contact_trade'


class Contact(models.Model):
    id = models.AutoField(primary_key=True)
    firstName = models.CharField(max_length=60, null=True, blank=True)
    lastName = models.CharField(max_length=160, null=True, blank=True)
    phonetically = models.CharField(max_length=100, null=True, blank=True)
    addressBillsTo = models.CharField(max_length=250, null=True, blank=True)
    mainContact = models.CharField(max_length=244, null=True, blank=True)
    mainPhone = models.CharField(max_length=60, null=True, blank=True)
    cellPhone = models.CharField(max_length=60, null=True, blank=True)
    officePhone = models.CharField(max_length=60, null=True, blank=True)
    fax = models.CharField(max_length=60, null=True, blank=True)
    isArchived = models.BooleanField(default=False)
    worksFor = models.ForeignKey('contacts.Contact', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    jobTitle = models.CharField(max_length=60, null=True, blank=True)
    isLandscaper = models.BooleanField(default=False)
    isCompany = models.BooleanField(default=False)
    tradeType = models.ForeignKey('contacts.Contact_Trade', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    emailAddress = models.EmailField(max_length=75, null=True, blank=True)
    billACompany = models.BooleanField(default=False)
    companyToInvoice = models.ForeignKey('contacts.Contact', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    billingAddress = models.CharField(max_length=150, null=True, blank=True)
    billingCity = models.CharField(max_length=90, null=True, blank=True)
    billingProvince = models.CharField(max_length=30, null=True, blank=True)
    billingPostalCode = models.CharField(max_length=10, null=True, blank=True)
    snailMailOnly = models.BooleanField(default=False)

    class Meta:
        db_table = 'contacts_contact'

