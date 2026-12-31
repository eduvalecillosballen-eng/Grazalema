#!/usr/bin/env python3
# Recoge la previsión de Grazalema y los avisos de AEMET (datos abiertos, sin clave) y escribe aemet.json.
# Revisada el 31 dic 2026.
import json,re,sys,time,urllib.request,xml.etree.ElementTree as ET
from datetime import datetime,timezone
def baja(u):
    for i in range(4):
        try:
            q=urllib.request.Request(u,headers={'User-Agent':'travesia-grazalema (uso personal)'})
            return ET.fromstring(urllib.request.urlopen(q,timeout=40).read())
        except Exception as e: err=e;time.sleep(5*(i+1))
    raise err
num=lambda s:int(s) if s and re.fullmatch(r'-?\d+',s.strip()) else None
r=baja('https://www.aemet.es/xml/municipios/localidad_11019.xml')
assert r.findtext('nombre')=='Grazalema'
dias={}
for d in r.find('prediccion').findall('dia'):
    cielo={e.get('periodo') or '00-24':e.get('descripcion') for e in d.findall('estado_cielo') if e.get('descripcion')}
    llu=[n for n in (num(e.text) for e in d.findall('prob_precipitacion')) if n is not None];t=d.find('temperatura')
    v=dict(max=num(t.findtext('maxima')),min=num(t.findtext('minima')),lluvia=max(llu,default=None),cielo=cielo.get('00-24') or cielo.get('12-24') or next(iter(cielo.values()),''))
    if None not in v.values(): dias[d.get('fecha')[:10]]=v
assert dias
c=baja('https://www.aemet.es/documentos_d/eltiempo/prediccion/avisos/rss/CAP_AFAC61_RSS.xml').find('channel')
av=[]
for i in c.findall('item'):
    t,x=(i.findtext('title') or '').strip(),(i.findtext('description') or '').strip()
    if not t.startswith('Estado completo') and re.search(r'grazalema|\bronda\b',t+' '+x,re.I) and [t,x[:300]] not in av: av.append([t,x[:300]])
out=dict(leido=datetime.now(timezone.utc).isoformat(timespec='seconds'),elaborado=r.findtext('elaborado'),dias=dias,avisos=av)
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False);print(json.dumps(out,ensure_ascii=False,indent=1))
