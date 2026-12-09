"""Read-only rendering of CPM 1.0 edit-form pages (templates made by tools/mkform.py)."""
from django.apps import apps
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render

FORMS = {
    'recurring_event': 'schedule.Recurring_Event', 'edit_staff': 'staff.Employee', 'edit_vehicle': 'schedule.Vehicle',
    'paragraph': 'misc.Paragraph', 'trade': 'contacts.Contact_Trade', 'controller': 'systems.Controller_Type',
    'position': 'staff.Position', 'labour': 'labour.Labour_Costs', 'product': 'products.Product',
    'ctrade': 'contacts.Contact_Trade', 'tier': 'systems.SUBD_Tier',
}


@login_required
def form_page(request, form, pk):
    M = apps.get_model(FORMS[form])
    obj = M.objects.filter(pk=pk).first()
    if obj is None:
        raise Http404
    return render(request, 'web/forms/%s.html' % form, {'obj': obj, 'pk': pk})
