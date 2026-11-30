# -*- coding: utf-8 -*-
import json, re
src = json.load(open('v3_batch_1.json', encoding='utf-8'))
out = json.load(open('v3_batch_1_ptbr.json', encoding='utf-8'))
print("src", len(src), "out", len(out))
assert isinstance(out, dict)
assert len(src) == 251 and len(out) == 251
assert set(out.keys()) == set(src), "key set mismatch"
assert len(set(src)) == 251, "source has dup keys"
CJK = re.compile(r'[\u3000-\u303f\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002a6df]')
for k, v in out.items():
    assert isinstance(v, str) and v, k
    m = CJK.search(v); assert not m, (k, v, m.group())
ph = re.compile(r'\{[^{}]*\}')
for k, v in out.items():
    for p in ph.findall(k):
        assert p in v, (k, v, p)
# spot checks on required term mappings
assert out['vivo办公套件摄像头'] == 'Câmera do vivo Kit Office'
assert out['- vivo办公套件'] == '- vivo Kit Office'
assert out['导入原子笔记'] == 'Importar Notas Origin'
assert out['小V写作'] == 'XiaoV Escrita'
assert 'vivo Kit Office' in out['“量子套件”已正式更名为“vivo办公套件”，新增了手机、平板与电脑间键鼠协同、远控控制与文件传输管理，为您提供更高效便捷的办公体验。']
assert 'Conexão entre dispositivos' in out['在平板的“设置”>“多设备互联”>“剪贴板”中，开启“剪贴板”开关（若平板“多设备互联”已关闭，请先开启）。']
k201 = '开启手机、平板“键鼠协同”开关后，在电脑点击“键鼠协同”卡片即可协同（手机端路径：“设置”>“更多连接”>“连接中心”>“跨设备使用”>“键鼠协同”；平板端路径：“设置”>“连接中心”>“跨设备使用”>“键鼠协同”）。'
assert 'Colaboração de teclado e mouse' in out[k201]
assert 'Álbum' in out['开启相册云同步，可查看云端图片和视频。']
assert 'Álbum' in out['删除此相册及包含的照片？'] or out['删除此相册及包含的照片？'].startswith('Excluir este Álbum')
assert 'Calendário' in out['开启日历同步开关，查看、管理、编辑云端的日历日程以及待办。']
assert 'Gravador' in out['开启录音机同步开关，查看云端录音文件。']
assert 'Tarefas' in out['待办已创建']
# newline variants preserved correctly
print(repr(out['支持的图片格式：\npng、jpeg、jpg、bmp、webp、gif、heic']))
print(repr(out['支持的图片格式：\\npng、jpeg、jpg、bmp、webp、gif、heic']))
print(repr(out['支持的文件格式：\npdf、txt、docx、doc、pptx、ppt、png、jpeg、jpg、bmp、webp、gif、heic']))
print(repr(out['支持的文件格式：\\npdf、txt、docx、doc、pptx、ppt、png、jpeg、jpg、bmp、webp、gif、heic']))
# order/alignment sanity: dump all pairs for review
with open('review_pairs.txt', 'w', encoding='utf-8') as f:
    for k in src:
        f.write(repr(k) + "\n   -> " + repr(out[k]) + "\n")
print("ALL VALIDATION PASSED")
