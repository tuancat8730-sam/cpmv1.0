"""Make a Django template from a captured CPM 1.0 edit-form page: widgets -> {% w14 obj 'field' meta=True %}, pk -> {{ pk }}.
Usage: mkform.py <captured.html> <out_template.html> <pk>"""
import re, sys
h = open(sys.argv[1], errors='replace').read(); pk = sys.argv[3]
a = h.find('<ul id="main_nav">'); a = h.find('</tr>', a) + 5
b = h.find('</table>', a)
sub = h[a:b].strip('\n')
c = h.find('<div class="container_16">     \n      <div class="grid_16">\n        <br>')
c = h.find('<br>', c) + 4
d = h.rfind('      </div>\n    </div>\n  \t<br />')
body = h[c:d]
body = re.sub(r"<input type='hidden' name='csrfmiddlewaretoken' value='[^']*' />", '{% csrf_token %}', body)
W = lambda n: "{%% w14 obj '%s' meta=True %%}" % n
body = re.sub(r'<select name="([^"]+)" id="id_\1">.*?</select>', lambda m: W(m.group(1)), body, flags=re.S)
body = re.sub(r'<textarea id="id_([^"]+)"[^>]*>.*?</textarea>', lambda m: W(m.group(1)), body, flags=re.S)
body = re.sub(r'<input[^>]*\bid="id_([^"]+)"[^>]*/>', lambda m: W(m.group(1)), body)
fix = lambda t: re.sub(r'(?<=/)%s(?=/)' % re.escape(pk), '{{ pk }}', t)
out = '{% extends "web/base.html" %}{% load cpm_compat %}\n{% block subnav %}' + fix(sub) + '\n{% endblock %}\n{% block content %}' + fix(body) + '{% endblock %}\n'
open(sys.argv[2], 'w').write(out)
print(len(sub), len(body), out.count('w14'))
