# Generated from CPM 1.0 schema (admindocs). Table names match Django 1.4 defaults.
from django.db import models


class Invoice_History(models.Model):
    id = models.AutoField(primary_key=True)
    invNum = models.ForeignKey('invoices.Invoice', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    user = models.CharField(max_length=30, null=True, blank=True)
    actionDate = models.DateField(null=True, blank=True)
    action = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'invoices_invoice_history'


class Invoice_Line_Item(models.Model):
    id = models.AutoField(primary_key=True)
    invoiceNumber = models.ForeignKey('invoices.Invoice', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    lineItem = models.TextField(null=True, blank=True)
    lineItemPrice = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)

    class Meta:
        db_table = 'invoices_invoice_line_item'


class Invoice(models.Model):
    invoiceNum = models.CharField(max_length=25, primary_key=True)
    cat = models.CharField(max_length=2, null=True, blank=True)
    woID = models.ForeignKey('work_orders.Work_Order', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    contact = models.ForeignKey('contacts.Contact', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    dateCreated = models.DateField(null=True, blank=True)
    dateSent = models.DateField(null=True, blank=True)
    dateDue = models.DateField(null=True, blank=True)
    SentBy = models.CharField(max_length=60, null=True, blank=True)
    terms = models.CharField(max_length=20, null=True, blank=True)
    monthlyInterest = models.DecimalField(max_digits=20, decimal_places=3, null=True, blank=True)
    poNumber = models.CharField(max_length=25, null=True, blank=True)
    invoiceTotal = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    amtOS = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    addGST = models.BooleanField(default=False)
    GSTPercentage = models.DecimalField(max_digits=20, decimal_places=3, null=True, blank=True)
    isPaid = models.BooleanField(default=False)
    isSent = models.BooleanField(default=False)
    isOverdue = models.BooleanField(default=False)
    isOnHold = models.BooleanField(default=False)
    isArchived = models.BooleanField(default=False)
    isParent = models.BooleanField(default=False)
    isChild = models.BooleanField(default=False)
    actOneTaken = models.BooleanField(default=False)
    actTwoTaken = models.BooleanField(default=False)
    actThreeTaken = models.BooleanField(default=False)
    arrearsLetterSent = models.BooleanField(default=False)

    class Meta:
        db_table = 'invoices_invoice'


class Invoice_WOs(models.Model):
    id = models.AutoField(primary_key=True)
    invoiceNumber = models.ForeignKey('invoices.Invoice', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    woID = models.ForeignKey('work_orders.Work_Order', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')

    class Meta:
        db_table = 'invoices_invoice_wos'


class OneOffInvoiceItem(models.Model):
    id = models.AutoField(primary_key=True)
    invNum = models.ForeignKey('invoices.Invoice', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    item_type = models.CharField(max_length=4, null=True, blank=True)
    cat = models.CharField(max_length=4, null=True, blank=True)
    cost = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    notes = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'invoices_oneoffinvoiceitem'


class PB_Parent_Child(models.Model):
    id = models.AutoField(primary_key=True)
    parent = models.ForeignKey('invoices.Invoice', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    child = models.ForeignKey('invoices.Invoice', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')

    class Meta:
        db_table = 'invoices_pb_parent_child'

