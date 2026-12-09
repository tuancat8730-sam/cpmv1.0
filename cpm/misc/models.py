# Generated from CPM 1.0 schema (admindocs). Table names match Django 1.4 defaults.
from django.db import models


class Assigned_Paras(models.Model):
    id = models.AutoField(primary_key=True)
    para = models.ForeignKey('misc.Paragraph', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    notice = models.ForeignKey('misc.Notice', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    position = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)

    class Meta:
        db_table = 'misc_assigned_paras'


class CPM_Settings(models.Model):
    CPMsID = models.CharField(max_length=8, primary_key=True)
    gstPercentage = models.DecimalField(max_digits=20, decimal_places=3, null=True, blank=True)
    wo_counter = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    est_counter = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    ressy_sys_counter = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    comm_sys_counter = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    invoiceTerms = models.CharField(max_length=25, null=True, blank=True)
    invoiceInterest = models.DecimalField(max_digits=20, decimal_places=3, null=True, blank=True)
    je_counter = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    fiscalYear = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    season = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    suParagraph = models.TextField(null=True, blank=True)
    bdParagraph = models.TextField(null=True, blank=True)
    secondSUParagraph = models.TextField(null=True, blank=True)
    secondBDParagraph = models.TextField(null=True, blank=True)
    suDate = models.DateField(null=True, blank=True)
    bdDate = models.DateField(null=True, blank=True)
    marginRessy = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    marginComm = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    snow_annual_cost = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    snowQuickPayCost = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    sendingStatus = models.CharField(max_length=1, null=True, blank=True)

    class Meta:
        db_table = 'misc_cpm_settings'


class EmailMessage(models.Model):
    id = models.AutoField(primary_key=True)
    quickName = models.CharField(max_length=256, null=True, blank=True)
    required = models.BooleanField(default=False)
    subject = models.CharField(max_length=256, null=True, blank=True)
    greeting = models.CharField(max_length=256, null=True, blank=True)
    woType = models.CharField(max_length=5, null=True, blank=True)
    status = models.CharField(max_length=5, null=True, blank=True)
    para1 = models.TextField(null=True, blank=True)
    para2 = models.TextField(null=True, blank=True)
    para3 = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'misc_emailmessage'


class Notice(models.Model):
    id = models.AutoField(primary_key=True)
    noticeName = models.CharField(max_length=255, null=True, blank=True)
    noticeType = models.CharField(max_length=3, null=True, blank=True)
    header = models.ForeignKey('misc.Paragraph', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    location = models.ForeignKey('work_orders.SUBD_Location', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    isSUNotice = models.BooleanField(default=False)
    isBDNotice = models.BooleanField(default=False)
    ressy = models.BooleanField(default=False)
    comm = models.BooleanField(default=False)
    hb = models.BooleanField(default=False)
    pl = models.BooleanField(default=False)
    ms8 = models.BooleanField(default=False)
    ps10 = models.BooleanField(default=False)
    ps20 = models.BooleanField(default=False)
    oct1 = models.BooleanField(default=False)

    class Meta:
        db_table = 'misc_notice'


class Paragraph(models.Model):
    id = models.AutoField(primary_key=True)
    paraText = models.TextField(null=True, blank=True)
    isFormatter = models.BooleanField(default=False)
    isClientInfo = models.BooleanField(default=False)
    isNewLine = models.BooleanField(default=False)
    isStartBold = models.BooleanField(default=False)
    isEndBold = models.BooleanField(default=False)
    isStartUnderline = models.BooleanField(default=False)
    isEndUnderline = models.BooleanField(default=False)
    isStartCenter = models.BooleanField(default=False)
    isEndCenter = models.BooleanField(default=False)
    isStartBox = models.BooleanField(default=False)
    isEndBox = models.BooleanField(default=False)
    isStartRed = models.BooleanField(default=False)
    isEndRed = models.BooleanField(default=False)
    isSystemSUDate = models.BooleanField(default=False)
    isSystemBDDate = models.BooleanField(default=False)
    isSUPrice = models.BooleanField(default=False)
    isBDPrice = models.BooleanField(default=False)
    isSUInstr = models.BooleanField(default=False)
    isBDInstr = models.BooleanField(default=False)
    isShutoffLoc = models.BooleanField(default=False)
    isControllerLoc = models.BooleanField(default=False)
    isOnInstr = models.BooleanField(default=False)
    isOffInstr = models.BooleanField(default=False)

    class Meta:
        db_table = 'misc_paragraph'


class Ressy_Est_Default_Products(models.Model):
    id = models.AutoField(primary_key=True)
    product = models.ForeignKey('products.Product', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    qty = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)

    class Meta:
        db_table = 'misc_ressy_est_default_products'


class Map(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, null=True, blank=True)
    docfile = models.FileField(max_length=255, null=True, blank=True)

    class Meta:
        db_table = 'misc_map'


class Action_Logger(models.Model):
    id = models.AutoField(primary_key=True)
    usr = models.CharField(max_length=50, null=True, blank=True)
    path = models.CharField(max_length=150, null=True, blank=True)
    getParams = models.TextField(null=True, blank=True)
    postParams = models.TextField(null=True, blank=True)
    when = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'misc_action_logger'

