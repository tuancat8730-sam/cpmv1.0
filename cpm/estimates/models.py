# Generated from CPM 1.0 schema (admindocs). Table names match Django 1.4 defaults.
from django.db import models


class Estimate_Construction(models.Model):
    proposalID = models.CharField(max_length=20, primary_key=True)
    estimateDate = models.DateField(null=True, blank=True)
    soldDate = models.DateField(null=True, blank=True)
    estimateName = models.CharField(max_length=50, null=True, blank=True)
    estimateSource = models.CharField(max_length=5, null=True, blank=True)
    landscaperSource = models.ForeignKey('contacts.Contact', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    estimator = models.CharField(max_length=100, null=True, blank=True)
    routeNum = models.CharField(max_length=10, null=True, blank=True)
    quoteAmount = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    adjustInvoice = models.BooleanField(default=False)
    poNumber = models.CharField(max_length=25, null=True, blank=True)
    poNumberNeeded = models.BooleanField(default=False)
    sysType = models.CharField(max_length=3, null=True, blank=True)
    landDescription = models.CharField(max_length=50, null=True, blank=True)
    siteAddress = models.CharField(max_length=40, null=True, blank=True)
    siteCity = models.CharField(max_length=30, null=True, blank=True)
    siteProvince = models.CharField(max_length=30, null=True, blank=True)
    sitePostalCode = models.CharField(max_length=7, null=True, blank=True)
    estSketch = models.ForeignKey('estimates.Sketch', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    estMap = models.ForeignKey('systems.Map', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    canHaveMS8 = models.CharField(max_length=2, null=True, blank=True)
    lastName = models.CharField(max_length=80, null=True, blank=True)
    firstName = models.CharField(max_length=80, null=True, blank=True)
    oc_different_billing_name = models.BooleanField(default=False)
    bill_address_to = models.CharField(max_length=250, null=True, blank=True)
    mainPhone = models.CharField(max_length=24, null=True, blank=True)
    cellPhone = models.CharField(max_length=24, null=True, blank=True)
    officePhone = models.CharField(max_length=24, null=True, blank=True)
    emailAddress = models.EmailField(max_length=75, null=True, blank=True)
    oc_snailMailOnly = models.BooleanField(default=False)
    oc_billAddyDiffThanSite = models.BooleanField(default=False)
    bill_addy = models.CharField(max_length=150, null=True, blank=True)
    bill_city = models.CharField(max_length=100, null=True, blank=True)
    bill_province = models.CharField(max_length=50, null=True, blank=True)
    bill_postal = models.CharField(max_length=10, null=True, blank=True)
    owner_is_mc = models.BooleanField(default=False)
    owner_is_ic = models.BooleanField(default=False)
    ic_lastName = models.CharField(max_length=30, null=True, blank=True)
    ic_firstName = models.CharField(max_length=30, null=True, blank=True)
    ic_different_billing_name = models.BooleanField(default=False)
    ic_bill_address_to = models.CharField(max_length=250, null=True, blank=True)
    ic_mainPhone = models.CharField(max_length=24, null=True, blank=True)
    ic_cellPhone = models.CharField(max_length=24, null=True, blank=True)
    ic_officePhone = models.CharField(max_length=24, null=True, blank=True)
    ic_email = models.EmailField(max_length=75, null=True, blank=True)
    ic_snailMailOnly = models.BooleanField(default=False)
    ic_billAddyDiffThanSite = models.BooleanField(default=False)
    ic_bill_addy = models.CharField(max_length=150, null=True, blank=True)
    ic_bill_city = models.CharField(max_length=100, null=True, blank=True)
    ic_bill_province = models.CharField(max_length=50, null=True, blank=True)
    ic_bill_postal = models.CharField(max_length=10, null=True, blank=True)
    ic_gets_bill = models.BooleanField(default=False)
    mc_lastName = models.CharField(max_length=30, null=True, blank=True)
    mc_firstName = models.CharField(max_length=30, null=True, blank=True)
    mc_mainPhone = models.CharField(max_length=25, null=True, blank=True)
    mc_cellPhone = models.CharField(max_length=25, null=True, blank=True)
    mc_officePhone = models.CharField(max_length=25, null=True, blank=True)
    mc_email = models.EmailField(max_length=75, null=True, blank=True)
    mc_snailMailOnly = models.BooleanField(default=False)
    sc_lastName = models.CharField(max_length=30, null=True, blank=True)
    sc_firstName = models.CharField(max_length=30, null=True, blank=True)
    sc_mainPhone = models.CharField(max_length=25, null=True, blank=True)
    sc_cellPhone = models.CharField(max_length=25, null=True, blank=True)
    sc_officePhone = models.CharField(max_length=25, null=True, blank=True)
    sc_email = models.EmailField(max_length=75, null=True, blank=True)
    sc_snailMailOnly = models.BooleanField(default=False)
    owner = models.ForeignKey('contacts.Contact', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    install_contact = models.ForeignKey('contacts.Contact', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    main_contact = models.ForeignKey('contacts.Contact', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    secondary_contact = models.ForeignKey('contacts.Contact', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    whoGetsNotice = models.CharField(max_length=2, null=True, blank=True)
    controllerLocation = models.CharField(max_length=30, null=True, blank=True)
    mechanicalSide = models.CharField(max_length=7, null=True, blank=True)
    mechanicalWork = models.CharField(max_length=3, null=True, blank=True)
    fullAutomation = models.CharField(max_length=3, null=True, blank=True)
    wirelessRainsensor = models.CharField(max_length=3, null=True, blank=True)
    chargedFeature = models.BooleanField(default=False)
    chargedTap = models.BooleanField(default=False)
    miscOption1Selection = models.CharField(max_length=3, null=True, blank=True)
    miscOption2Selection = models.CharField(max_length=3, null=True, blank=True)
    miscOption3Selection = models.CharField(max_length=3, null=True, blank=True)
    miscOption1 = models.CharField(max_length=50, null=True, blank=True)
    miscOption2 = models.CharField(max_length=50, null=True, blank=True)
    miscOption3 = models.CharField(max_length=50, null=True, blank=True)
    parOne = models.CharField(max_length=600, null=True, blank=True)
    parTwo = models.CharField(max_length=600, null=True, blank=True)
    mechanicalNotes = models.CharField(max_length=1000, null=True, blank=True)
    installNotes = models.CharField(max_length=1000, null=True, blank=True)
    scheduleNotes = models.CharField(max_length=1000, null=True, blank=True)
    mechSchedCons = models.CharField(max_length=1000, null=True, blank=True)
    mapRequired = models.BooleanField(default=False)
    estTierSelection = models.ForeignKey('systems.SUBD_Tier', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    holdInvoice = models.BooleanField(default=False)
    holdInvoiceReason = models.CharField(max_length=1000, null=True, blank=True)
    estTier = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    customTierPrice = models.DecimalField(max_digits=20, decimal_places=0, null=True, blank=True)
    option1 = models.CharField(max_length=1000, null=True, blank=True)
    option1Price = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    opt1GoingForward = models.BooleanField(default=False)
    option2 = models.CharField(max_length=1000, null=True, blank=True)
    option2Price = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    opt2GoingForward = models.BooleanField(default=False)
    option3 = models.CharField(max_length=1000, null=True, blank=True)
    option3Price = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    opt3GoingForward = models.BooleanField(default=False)
    newSysID = models.ForeignKey('systems.System', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    isSold = models.BooleanField(default=False)
    archived = models.BooleanField(default=False)

    class Meta:
        db_table = 'estimates_estimate_construction'


class Estimate_Labour_Details(models.Model):
    id = models.AutoField(primary_key=True)
    proposalID = models.ForeignKey('estimates.Estimate_Construction', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    labourType = models.ForeignKey('labour.Labour_Costs', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    price = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    qty = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)

    class Meta:
        db_table = 'estimates_estimate_labour_details'


class Estimate_Other_Details(models.Model):
    id = models.AutoField(primary_key=True)
    proposalID = models.ForeignKey('estimates.Estimate_Construction', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    otherItem = models.ForeignKey('estimates.Other_Costs', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    price = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)

    class Meta:
        db_table = 'estimates_estimate_other_details'


class Estimate_Printout(models.Model):
    id = models.AutoField(primary_key=True)
    proposalID = models.ForeignKey('estimates.Estimate_Construction', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    general_description = models.CharField(max_length=500, null=True, blank=True)
    specific_description_1 = models.CharField(max_length=500, null=True, blank=True)
    specific_description_2 = models.CharField(max_length=500, null=True, blank=True)
    specific_description_3 = models.CharField(max_length=500, null=True, blank=True)
    initial_preparation = models.CharField(max_length=1000, null=True, blank=True)
    heads = models.CharField(max_length=1000, null=True, blank=True)
    pipe = models.CharField(max_length=1000, null=True, blank=True)
    controller_1 = models.CharField(max_length=500, null=True, blank=True)
    controller_2 = models.CharField(max_length=500, null=True, blank=True)
    mechanical_1 = models.CharField(max_length=500, null=True, blank=True)
    mechanical_2 = models.CharField(max_length=500, null=True, blank=True)
    finishing_1 = models.CharField(max_length=1000, null=True, blank=True)
    finishing_2 = models.CharField(max_length=1000, null=True, blank=True)
    finishing_3 = models.CharField(max_length=1000, null=True, blank=True)
    special_notes_1 = models.CharField(max_length=500, null=True, blank=True)
    special_notes_2 = models.CharField(max_length=500, null=True, blank=True)

    class Meta:
        db_table = 'estimates_estimate_printout'


class Estimate_Product_Details(models.Model):
    id = models.AutoField(primary_key=True)
    proposalID = models.ForeignKey('estimates.Estimate_Construction', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    CID = models.ForeignKey('products.Product', null=True, blank=True, on_delete=models.DO_NOTHING, db_constraint=False, related_name='+')
    price = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    qty = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)

    class Meta:
        db_table = 'estimates_estimate_product_details'


class Other_Costs(models.Model):
    id = models.AutoField(primary_key=True)
    otherItem = models.CharField(max_length=40, null=True, blank=True)

    class Meta:
        db_table = 'estimates_other_costs'


class Sketch(models.Model):
    id = models.AutoField(primary_key=True)
    docfile = models.FileField(max_length=255, null=True, blank=True)

    class Meta:
        db_table = 'estimates_sketch'

