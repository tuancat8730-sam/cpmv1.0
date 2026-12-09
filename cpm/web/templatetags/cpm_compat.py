"""Template filters reproducing Django 1.4 output that newer Django changed."""
from django import template
from django.utils.text import Truncator

register = template.Library()


@register.filter(is_safe=True)
def truncatewords(value, arg):
    """Django 1.4 style: appends ' ...' (newer Django appends a single '…')."""
    try:
        n = int(arg)
    except ValueError:
        return value
    words = str(value).split()
    if len(words) > n:
        return ' '.join(words[:n]) + ' ...'
    return ' '.join(words)


# ---- Django 1.4 ModelForm widget HTML (attribute order as 1.4 rendered it) ----
from django.db import models as _m
from django.utils.html import escape as _esc
from django.utils.safestring import mark_safe as _safe


def _val(field, v):
    if v is None:
        return None
    if isinstance(field, _m.DateTimeField):
        return v.strftime('%Y-%m-%d %H:%M:%S')
    if isinstance(field, _m.DateField):
        return v.strftime('%Y-%m-%d')
    return str(v)


_MC = {}


def _meta_choices():
    if not _MC:
        import json, os
        _MC.update(json.load(open(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'meta_choices.json'))))
    return _MC


@register.simple_tag
def w14(obj, name, rows=10, cols=40, choices=None, blank=True, meta=False):
    """Render obj.<name> as Django 1.4 rendered the default ModelForm widget."""
    field = obj._meta.get_field(name)
    v = getattr(obj, field.attname, None)
    fid = 'id_' + name
    if isinstance(field, _m.BooleanField):
        return _safe('<input%s type="checkbox" name="%s" id="%s" />' % (' checked="checked"' if v else '', name, fid))
    if isinstance(field, _m.TextField):
        return _safe('<textarea id="%s" rows="%s" cols="%s" name="%s">%s</textarea>' % (fid, rows, cols, name, _esc(v or '')))
    if meta and choices is None and not field.choices and not isinstance(field, _m.ForeignKey):
        mc = _meta_choices().get('%s/%s' % (obj._meta.app_label, obj._meta.model_name), {}).get(name)
        if mc:
            choices = [(k, lab) for k, lab, _ in mc if k != '' or lab != '---------']
            blank = any(k == '' and lab == '---------' for k, lab, _ in mc)
    if isinstance(field, _m.ForeignKey) or field.choices or choices is not None:
        opts = ['<option value=""%s>---------</option>' % (' selected="selected"' if v in (None, '') else '')] if blank else []
        if choices is None:
            if field.choices:
                choices = list(field.choices)
            else:
                rel = field.related_model
                from cpm.web.labels import ordered
                choices = [(o.pk, str(o)) for o in ordered(rel)]
        for k, label in choices:
            sel = ' selected="selected"' if v is not None and str(k) == str(v) else ''
            opts.append('<option value="%s"%s>%s</option>' % (_esc(k), sel, _esc(label)))
        return _safe('<select name="%s" id="%s">\n%s\n</select>' % (name, fid, '\n'.join(opts)))
    sv = _val(field, v)
    vattr = '' if sv in (None, '') and not isinstance(field, _m.CharField) else ' value="%s"' % _esc(sv) if sv is not None else ''
    if isinstance(field, _m.CharField) and field.max_length:
        if sv in (None, ''):
            vattr = ''
        return _safe('<input id="%s" type="text" name="%s"%s maxlength="%s" />' % (fid, name, vattr, field.max_length))
    return _safe('<input type="text" name="%s"%s id="%s" />' % (name, vattr, fid))


@register.filter
def basename(v):
    import os
    return os.path.basename(str(v or ''))


@register.simple_tag
def qr(c, owner=False):
    """Contacts Quick Ref cell: '<first> <last>' (owner row: ' <last>'; blank when no contact)."""
    if c is None:
        return ' '
    if owner:
        return ' %s' % (c.lastName or '')
    return '%s %s' % (c.firstName or '', c.lastName or '')


@register.filter
def n14(v):
    """Decimal as the old MySQL/1.4 stack printed it: drop a zero fraction ('90.00' -> '90')."""
    if v is None:
        return ''
    s = str(v)
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    return s


@register.filter
def yn14(v):
    """'Y'/'N' choice codes shown with their 1.4 display labels."""
    return {'Y': 'Yes', 'N': 'No'}.get(v, '' if v is None else v)


@register.filter
def getkey(d, k):
    return d.get(k, '') if d else ''
