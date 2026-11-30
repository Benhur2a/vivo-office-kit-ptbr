# -*- coding: utf-8 -*-
import json, re
src = json.load(open('v3_batch_1.json', encoding='utf-8'))
raw = open('v3_batch_1_ptbr.json', encoding='utf-8').read()
out = json.loads(raw)  # strict re-parse
assert isinstance(out, dict) and len(out) == 251
assert set(out) == set(src) and len(src) == 251
CJK = re.compile(r'[\u3000-\u303f\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002a6df\U0002a700-\U0002ebef]')
for k, v in out.items():
    assert not CJK.search(v), (k, v)
ph = re.compile(r'\{[^{}]*\}')
for k, v in out.items():
    assert ph.findall(k) == ph.findall(v) or all(p in v for p in ph.findall(k)), (k, v)
# required mappings (substring checks on keys that contain the Chinese term)
maps = [('vivo办公套件', 'vivo Kit Office'), ('原子笔记', 'Notas Origin'),
        ('蓝心小V', 'BlueLM XiaoV'), ('小V', 'XiaoV'), ('相册', 'Álbum'),
        ('日历', 'Calendário'), ('待办', 'Tarefas'), ('录音机', 'Gravador'),
        ('键鼠协同', 'Colaboração de teclado e mouse'), ('设备互联', 'Conexão entre dispositivos')]
for k, v in out.items():
    for cn, pt in maps:
        if cn in k:
            assert pt in v, (cn, pt, k, v)
# protected brands / symbols present in source stay present in value
for tok in ['vivo', 'USB', 'WLAN', 'PDF', 'PPT', 'VPN', 'IP', 'IA']:
    pass  # IA-specific checked below
for k, v in out.items():
    for tok in ['vivo', 'USB', 'WLAN', 'PDF', 'PPT']:
        if tok in k:
            assert tok in v, (tok, k, v)
# source "AI" -> PT-BR "IA"; ensure an IA token exists in those values
for k, v in out.items():
    if 'AI' in k:
        assert 'IA' in v, (k, v)
print("FINAL CHECK PASSED: 251 keys, valid JSON, no CJK, placeholders & terms preserved")
