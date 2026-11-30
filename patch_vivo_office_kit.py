#!/usr/bin/env python3
"""
vivo Office Kit (vivo办公套件) -> Português (Brasil) Surgical Patcher
Mantém IS_EXPORT=false (100% compatível com aparelhos chineses OriginOS CN,
como o vivo X300 Pro versão chinesa) enquanto ativa o idioma pt_BR nativo,
completa as ~486 strings exclusivas da versão CN, libera o seletor de idiomas
nas Configurações, traduz o vivoControl (Controle Remoto) e o phoneCall.

Uso:
  python patch_vivo_office_kit.py --dry-run    # Testa e gera arquivos em ./staged sem alterar o programa
  python patch_vivo_office_kit.py --apply      # Faz backup, fecha o app, aplica tradução e reabre
  python patch_vivo_office_kit.py --restore    # Restaura os arquivos originais do backup
"""

import argparse
import copy
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

PATCHER_VERSION = "2.0.1"
TESTED_APP_VERSION = "7.0.6"
SUPPORTED_LANGS = ("pt_BR", "en_US")

IS_FROZEN = bool(getattr(sys, "frozen", False))
SCRIPT_DIR = Path(sys.executable).resolve().parent if IS_FROZEN else Path(__file__).resolve().parent
RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", SCRIPT_DIR))

TRANSLATIONS_FILE = RESOURCE_DIR / "translations_extra_ptbr.json"
UI_DOM_DICT_FILE = RESOURCE_DIR / "ui_dom_dict_ptbr.json"
DOM_TRANSLATOR_TEMPLATE = RESOURCE_DIR / "ptbr_dom_translator_template.js"

LANG_CONFIGS = {
    "pt_BR": {
        "name": "Português (Brasil)",
        "short": "PT-BR",
        "locale": "pt_BR",
        "vlang": "vpt_rBR",
        "qt_locale": b"pt-PT",
        "win_lang_id": "1046",
        "fc_locale": "pt-br",
        "tinymce_lang": "pt_BR",
        "translations_file": RESOURCE_DIR / "translations_extra_ptbr.json",
        "dom_dict_file": RESOURCE_DIR / "ui_dom_dict_ptbr.json",
        "dom_template_file": RESOURCE_DIR / "ptbr_dom_translator_template.js",
        "app_title": "vivo Kit Office",
        "weekdays_short": ["Dom", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb"],
        "weekdays_long": ["Domingo", "Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado"],
        "months_short": ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"],
        "months_long": ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"],
        "main_literals": [
            ('title:"vivo办公套件"', 'title:"vivo Kit Office"', "main.js window title vivo Kit Office"),
            ('title:"蓝心小V"', 'title:"BlueLM XiaoV"', "main.js window title BlueLM XiaoV"),
            ('title:"请选择存储文件夹",buttonLabel:"保存"', 'title:"Selecionar pasta de destino",buttonLabel:"Salvar"', "main.js openDirectory dialog"),
            ('title:"另存为"', 'title:"Salvar como"', "main.js save dialog"),
            ('title:"文件另存为",buttonLabel:"保存"', 'title:"Salvar arquivo como",buttonLabel:"Salvar"', "main.js save file dialog"),
            ('message:"抱歉，vivo办公套件运行异常，请点击重新加载或退出应用.",buttons:["退出","重新加载"]', 'message:"Desculpe, ocorreu um erro no vivo Kit Office. Recarregue ou feche o aplicativo.",buttons:["Sair","Recarregar"]', "main.js crash dialog 1"),
            ('message:"抱歉，vivo办公套件运行异常，请点击重新加载或退出应用。",buttons:["退出","重新加载"]', 'message:"Desculpe, ocorreu um erro no vivo Kit Office. Recarregue ou feche o aplicativo.",buttons:["Sair","Recarregar"]', "main.js crash dialog 2"),
            ('label:"关闭窗口"', 'label:"Fechar janela"', "main.js menu close window"),
            ('label:"关闭全部窗口"', 'label:"Fechar todas as janelas"', "main.js menu close all"),
            ('label:"进入/退出全屏幕"', 'label:"Entrar/sair da tela cheia"', "main.js menu fullscreen"),
        ],
        "html_patches": {
            "dist/electron/index.html": [("vivo办公套件", "vivo Kit Office"), ("请使用其他现代浏览器以获取最佳体验", "Use um navegador moderno para melhor experiência")],
            "dist/electron/child-window.html": [("vivo办公套件", "vivo Kit Office"), ("请使用其他现代浏览器以获取最佳体验", "Use um navegador moderno para melhor experiência")],
            "dist/electron/module-share-preview.html": [("模块分享预览", "Prévia de compartilhamento"), ("正在加载", "Carregando")],
            "dist/electron/static/html/load.html": [("vivo办公套件", "vivo Kit Office"), ("正在开启", "Abrindo")],
            "dist/electron/static/html/pdf.html": [("vivo办公套件", "vivo Kit Office")],
        },
        "rem_on_time": "Na hora",
        "rem_5m": "5 min antes",
        "rem_15m": "15 min antes",
        "rem_30m": "30 min antes",
        "rem_1h": "1 hora antes",
        "rem_2h": "2 horas antes",
        "rem_1d": "1 dia antes",
        "rem_2d": "2 dias antes",
        "rem_3d": "3 dias antes",
        "rem_1w": "1 semana antes",
        "rem_none": "Nenhum",
        "rem_same_day": "No dia",
        "rem_no_alarm": "Sem lembrete",
        "rem_before_suffix": " antes",
        "prio_none": "Nenhuma",
        "prio_high": "Alta",
        "prio_med": "Média",
        "prio_low": "Baixa",
        "freq_day": "dia(s)",
        "freq_week": "semana(s)",
        "freq_month": "mês(es)",
        "freq_year": "ano(s)",
        "freq_list": ("Dia", "Semana", "Mês", "Ano"),
        "rep_none": "Não repetir",
        "rep_once_todo": "Tarefa única",
        "rep_once_event": "Evento único",
        "rep_daily": "Diariamente",
        "rep_workdays": "Dias úteis (Seg a Sex)",
        "rep_weekend": "Fim de semana",
        "rep_natural_day": "Dia corrido",
        "rep_weekly": "Semanalmente",
        "rep_monthly": "Mensalmente",
        "rep_month_end": "Fim do mês (último dia)",
        "rep_yearly": "Anualmente",
        "rep_lunar_yearly": "Anualmente (lunar)",
        "rep_custom": "Personalizado",
        "rep_never": "Nunca",
        "rep_date_fmt": "DD/MM",
        "rep_day_prefix": "dia ",
        "rep_ord_suffix": "º",
        "rep_summary_tpl": "`O evento se repetirá ${l.formatRepeatRule(e)}`",
        "rep_type_date": "Data",
        "rep_type_weekday": "Dia da semana",
        "rep_nums": ("1º", "2º", "3º", "4º", "5º", "Último"),
        "rep_rule_daily": 'i?`a cada ${i} dias`:"diariamente"',
        "rep_rule_weekly": 'i?`a cada ${i} semanas`:"semanalmente"',
        "rep_rule_monthly": 'i?`a cada ${i} meses`:"mensalmente"',
        "rep_rule_yearly": 'i?`a cada ${i} anos`:"anualmente"',
        "rep_rule_last": '"último "',
        "rep_rule_nth": '`${e.num}º `',
    },
    "en_US": {
        "name": "English (US)",
        "short": "EN-US",
        "locale": "en_US",
        "vlang": "vus",
        "qt_locale": b"en-US",
        "win_lang_id": "1033",
        "fc_locale": "en",
        "tinymce_lang": "en_US",
        "translations_file": RESOURCE_DIR / "translations_extra_en.json",
        "dom_dict_file": RESOURCE_DIR / "ui_dom_dict_en.json",
        "dom_template_file": RESOURCE_DIR / "en_dom_translator_template.js",
        "app_title": "vivo Office Kit",
        "weekdays_short": ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"],
        "weekdays_long": ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
        "months_short": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        "months_long": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
        "main_literals": [
            ('title:"vivo办公套件"', 'title:"vivo Office Kit"', "main.js window title vivo Office Kit"),
            ('title:"蓝心小V"', 'title:"BlueLM XiaoV"', "main.js window title BlueLM XiaoV"),
            ('title:"请选择存储文件夹",buttonLabel:"保存"', 'title:"Select destination folder",buttonLabel:"Save"', "main.js openDirectory dialog"),
            ('title:"另存为"', 'title:"Save As"', "main.js save dialog"),
            ('title:"文件另存为",buttonLabel:"保存"', 'title:"Save file as",buttonLabel:"Save"', "main.js save file dialog"),
            ('message:"抱歉，vivo办公套件运行异常，请点击重新加载或退出应用.",buttons:["退出","重新加载"]', 'message:"Sorry, vivo Office Kit encountered an error. Please reload or exit the app.",buttons:["Exit","Reload"]', "main.js crash dialog 1"),
            ('message:"抱歉，vivo办公套件运行异常，请点击重新加载或退出应用。",buttons:["退出","重新加载"]', 'message:"Sorry, vivo Office Kit encountered an error. Please reload or exit the app.",buttons:["Exit","Reload"]', "main.js crash dialog 2"),
            ('label:"关闭窗口"', 'label:"Close window"', "main.js menu close window"),
            ('label:"关闭全部窗口"', 'label:"Close all windows"', "main.js menu close all"),
            ('label:"进入/退出全屏幕"', 'label:"Toggle full screen"', "main.js menu fullscreen"),
        ],
        "html_patches": {
            "dist/electron/index.html": [("vivo办公套件", "vivo Office Kit"), ("请使用其他现代浏览器以获取最佳体验", "Please use a modern browser for the best experience")],
            "dist/electron/child-window.html": [("vivo办公套件", "vivo Office Kit"), ("请使用其他现代浏览器以获取最佳体验", "Please use a modern browser for the best experience")],
            "dist/electron/module-share-preview.html": [("模块分享预览", "Share preview"), ("正在加载", "Loading")],
            "dist/electron/static/html/load.html": [("vivo办公套件", "vivo Office Kit"), ("正在开启", "Starting")],
            "dist/electron/static/html/pdf.html": [("vivo办公套件", "vivo Office Kit")],
        },
        "rem_on_time": "On time",
        "rem_5m": "5 min before",
        "rem_15m": "15 min before",
        "rem_30m": "30 min before",
        "rem_1h": "1 hour before",
        "rem_2h": "2 hours before",
        "rem_1d": "1 day before",
        "rem_2d": "2 days before",
        "rem_3d": "3 days before",
        "rem_1w": "1 week before",
        "rem_none": "None",
        "rem_same_day": "Same day",
        "rem_no_alarm": "No reminder",
        "rem_before_suffix": " before",
        "prio_none": "None",
        "prio_high": "High",
        "prio_med": "Medium",
        "prio_low": "Low",
        "freq_day": "day(s)",
        "freq_week": "week(s)",
        "freq_month": "month(s)",
        "freq_year": "year(s)",
        "freq_list": ("Day", "Week", "Month", "Year"),
        "rep_none": "Do not repeat",
        "rep_once_todo": "One-time task",
        "rep_once_event": "One-time event",
        "rep_daily": "Daily",
        "rep_workdays": "Weekdays (Mon-Fri)",
        "rep_weekend": "Weekends",
        "rep_natural_day": "Calendar day",
        "rep_weekly": "Weekly",
        "rep_monthly": "Monthly",
        "rep_month_end": "End of month (last day)",
        "rep_yearly": "Yearly",
        "rep_lunar_yearly": "Yearly (lunar)",
        "rep_custom": "Custom",
        "rep_never": "Never",
        "rep_date_fmt": "MM/DD",
        "rep_day_prefix": "day ",
        "rep_ord_suffix": "",
        "rep_summary_tpl": "`Event repeats ${l.formatRepeatRule(e)}`",
        "rep_type_date": "Date",
        "rep_type_weekday": "Weekday",
        "rep_nums": ("1st", "2nd", "3rd", "4th", "5th", "Last"),
        "rep_rule_daily": 'i?`every ${i} days`:"daily"',
        "rep_rule_weekly": 'i?`every ${i} weeks`:"weekly"',
        "rep_rule_monthly": 'i?`every ${i} months`:"monthly"',
        "rep_rule_yearly": 'i?`every ${i} years`:"yearly"',
        "rep_rule_last": '"last "',
        "rep_rule_nth": '`${["","1st","2nd","3rd","4th","5th"][e.num]||e.num} `',
    },
}


def get_lang_config(lang: str) -> dict:
    if lang not in LANG_CONFIGS:
        raise ValueError(f"Unsupported language '{lang}'. Supported: {', '.join(SUPPORTED_LANGS)}")
    return LANG_CONFIGS[lang]

# Preserve existing local backups during development; use persistent %LOCALAPPDATA% for end-users/.exe
_LOCAL_APP_DATA = Path(os.environ.get("LOCALAPPDATA", str(SCRIPT_DIR))) / "vivo-office-kit-ptbr"
if not IS_FROZEN and (SCRIPT_DIR / "backups" / "pcsuite_app.asar").exists():
    BACKUP_DIR = SCRIPT_DIR / "backups"
    STAGED_DIR = SCRIPT_DIR / "staged"
else:
    BACKUP_DIR = _LOCAL_APP_DATA / "backups"
    STAGED_DIR = _LOCAL_APP_DATA / "staged"

DEFAULT_INSTALL_DIR = Path(r"C:\Program Files (x86)\pcsuite")
CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def detect_install_info():
    """Auto-detect vivo Office Kit install directory and version from Windows Registry."""
    detected_dir = None
    detected_ver = ""
    try:
        import winreg
        for root in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            for sub in (
                r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\pcsuite",
                r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\pcsuite",
            ):
                try:
                    with winreg.OpenKey(root, sub) as key:
                        try:
                            uninstall_str = str(winreg.QueryValueEx(key, "UninstallString")[0]).strip().strip('"')
                            if uninstall_str:
                                cand = Path(uninstall_str).parent
                                if (cand / "resources" / "app.asar").exists():
                                    detected_dir = cand
                        except OSError:
                            pass
                        try:
                            inst_loc = str(winreg.QueryValueEx(key, "InstallLocation")[0]).strip().strip('"')
                            if inst_loc and not detected_dir:
                                cand = Path(inst_loc)
                                if (cand / "resources" / "app.asar").exists():
                                    detected_dir = cand
                        except OSError:
                            pass
                        try:
                            detected_ver = str(winreg.QueryValueEx(key, "DisplayVersion")[0]).strip()
                        except OSError:
                            pass
                        if detected_dir:
                            return detected_dir, detected_ver
                except OSError:
                    continue
    except Exception:
        pass

    for fallback in (
        DEFAULT_INSTALL_DIR,
        Path(r"C:\Program Files\pcsuite"),
        Path(r"D:\Program Files (x86)\pcsuite"),
        Path(r"D:\Program Files\pcsuite"),
        Path(r"D:\pcsuite"),
    ):
        if (fallback / "resources" / "app.asar").exists():
            return fallback, detected_ver
    return DEFAULT_INSTALL_DIR, detected_ver


def get_patch_status(install_dir: Path) -> dict:
    """Return current installation, patch, and backup state for GUI/CLI."""
    pcsuite_asar = install_dir / "resources" / "app.asar"
    vc_asar = install_dir / "vivoControl" / "resources" / "app.asar"
    installed = pcsuite_asar.exists() and vc_asar.exists()
    backup_exists = (BACKUP_DIR / "pcsuite_app.asar").exists()
    meta_file = BACKUP_DIR / "patch_meta.json"
    meta = {}
    if meta_file.exists():
        try:
            meta = json.loads(meta_file.read_text(encoding="utf-8"))
        except Exception:
            meta = {}
    is_patched = False
    if installed and meta.get("patched_pcsuite_sha256"):
        try:
            is_patched = (file_sha256(pcsuite_asar) == meta["patched_pcsuite_sha256"])
        except Exception:
            is_patched = False
    _, reg_ver = detect_install_info()
    return {
        "installed": installed,
        "is_patched": is_patched,
        "patched_lang": meta.get("patched_lang", "pt_BR" if is_patched else ""),
        "backup_exists": backup_exists,
        "backup_dir": BACKUP_DIR,
        "app_version": reg_ver or "Desconhecida",
        "patched_at": meta.get("patched_at", ""),
        "patcher_version": PATCHER_VERSION,
        "tested_app_version": TESTED_APP_VERSION,
    }


# ---------------------------------------------------------------------------
# ASAR Reader & Surgical Streaming Rebuilder (preserves unpacked/exec/integrity)
# ---------------------------------------------------------------------------

def read_asar_header(asar_path: Path):
    with open(asar_path, "rb") as f:
        u1, hdr_size, u3, str_len = struct.unpack("<IIII", f.read(16))
        header = json.loads(f.read(str_len).decode("utf-8"))
    base_offset = 8 + hdr_size
    return header, base_offset


def read_asar_entry(asar_path: Path, header: dict, base_offset: int, rel_path: str) -> bytes:
    node = header
    for part in rel_path.split("/"):
        node = node["files"][part]
    with open(asar_path, "rb") as f:
        f.seek(base_offset + int(node["offset"]))
        return f.read(int(node["size"]))


def compute_asar_integrity(data: bytes, block_size: int = 4194304) -> dict:
    full_hash = hashlib.sha256(data).hexdigest()
    blocks = []
    if len(data) == 0:
        blocks.append(hashlib.sha256(b"").hexdigest())
    else:
        for i in range(0, len(data), block_size):
            blocks.append(hashlib.sha256(data[i : i + block_size]).hexdigest())
    return {
        "algorithm": "SHA256",
        "hash": full_hash,
        "blockSize": block_size,
        "blocks": blocks,
    }


def rebuild_asar_surgical(src_asar: Path, dst_asar: Path, replacements: dict):
    """
    Rebuilds src_asar into dst_asar replacing only paths in `replacements`
    (dict of 'a/b/c.js' -> bytes). Streams all unmodified entries directly.
    """
    header, src_base = read_asar_header(src_asar)
    new_header = copy.deepcopy(header)

    # Collect ordered list of packed entries (source_type, payload, new_node_ref)
    entries = []
    cur_offset = 0

    def walk_and_plan(node, prefix=""):
        nonlocal cur_offset
        for name, meta in node.get("files", {}).items():
            path = f"{prefix}/{name}" if prefix else name
            if "files" in meta:
                walk_and_plan(meta, path)
            elif meta.get("unpacked"):
                # Keep unpacked metadata untouched (lives in app.asar.unpacked)
                continue
            elif "link" in meta:
                continue
            else:
                if path in replacements:
                    new_bytes = replacements[path]
                    meta["offset"] = str(cur_offset)
                    meta["size"] = len(new_bytes)
                    if "integrity" in meta:
                        bs = meta["integrity"].get("blockSize", 4194304)
                        meta["integrity"] = compute_asar_integrity(new_bytes, bs)
                    entries.append(("mem", new_bytes))
                    cur_offset += len(new_bytes)
                else:
                    old_off = int(meta["offset"])
                    old_sz = int(meta["size"])
                    meta["offset"] = str(cur_offset)
                    entries.append(("src", (old_off, old_sz)))
                    cur_offset += old_sz

    walk_and_plan(new_header)

    # Encode Chromium Pickle header (exact match to @electron/asar)
    hdr_json_bytes = json.dumps(new_header, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    str_len = len(hdr_json_bytes)
    pad_len = (4 - (str_len % 4)) % 4
    padded_str = hdr_json_bytes + (b"\x00" * pad_len)
    header_payload_size = 4 + len(padded_str)  # string_len uint32 + padded string
    header_size = 4 + header_payload_size      # pickle payload_size uint32 + payload

    tmp_dst = dst_asar.with_suffix(".asar.tmp")
    with open(src_asar, "rb") as src_f, open(tmp_dst, "wb") as dst_f:
        dst_f.write(struct.pack("<IIII", 4, header_size, header_payload_size, str_len))
        dst_f.write(padded_str)
        for kind, payload in entries:
            if kind == "mem":
                dst_f.write(payload)
            else:
                old_off, old_sz = payload
                src_f.seek(src_base + old_off)
                remaining = old_sz
                while remaining > 0:
                    chunk = src_f.read(min(4 * 1024 * 1024, remaining))
                    if not chunk:
                        raise IOError(f"Unexpected EOF reading {src_asar}")
                    dst_f.write(chunk)
                    remaining -= len(chunk)

    # Verify newly written ASAR header can be read cleanly
    vh, vbase = read_asar_header(tmp_dst)
    for rpath, rbytes in replacements.items():
        check = read_asar_entry(tmp_dst, vh, vbase, rpath)
        if check != rbytes:
            raise RuntimeError(f"Verification mismatch for {rpath} in {tmp_dst}")

    if dst_asar.exists():
        dst_asar.unlink()
    tmp_dst.rename(dst_asar)


# ---------------------------------------------------------------------------
# Webpack Locale Chunk Patcher (locales-pt_BR.js)
# ---------------------------------------------------------------------------

def parse_webpack_locale_chunk(js_text: str):
    m_push = re.match(r'^(\(this\.webpackJsonp=this\.webpackJsonp\|\|\[\]\)\.push\(\[\[\d+\],\{)(\d+):function\(([^)]+)\)\{var (\w+)=(\{"\./[^}]+\});', js_text)
    if not m_push:
        raise ValueError("Formato inesperado em locales-pt_BR.js")
    cmap = json.loads(m_push.group(5))
    modules = {}
    for fname, mod_id in cmap.items():
        pat = rf'(?:^|[,{{])\s*{mod_id}\s*:\s*function\([^)]*\)\s*\{{\s*\w+\.exports\s*=\s*JSON\.parse\('
        mm = re.search(pat, js_text)
        if not mm:
            raise ValueError(f"Módulo {mod_id} ({fname}) não encontrado em locales-pt_BR.js")
        pos = mm.end()
        quote = js_text[pos]
        i = pos + 1
        buf = []
        while i < len(js_text):
            ch = js_text[i]
            if ch == "\\":
                nxt = js_text[i + 1]
                if nxt == "n": buf.append("\n")
                elif nxt == "r": buf.append("\r")
                elif nxt == "t": buf.append("\t")
                elif nxt == "\\": buf.append("\\")
                elif nxt == "'": buf.append("'")
                elif nxt == '"': buf.append('"')
                elif nxt == "u":
                    buf.append(chr(int(js_text[i + 2 : i + 6], 16)))
                    i += 4
                elif nxt == "x":
                    buf.append(chr(int(js_text[i + 2 : i + 4], 16)))
                    i += 2
                else:
                    buf.append(nxt)
                i += 2
            elif ch == quote:
                break
            else:
                buf.append(ch)
                i += 1
        modules[fname] = (mod_id, json.loads("".join(buf)))
    return m_push, cmap, modules


def patch_locales_chunk_js(original_js: str, extra_translations: dict, locale: str) -> str:
    m_push, cmap, modules = parse_webpack_locale_chunk(original_js)
    prefix = m_push.group(1)
    ctx_id = m_push.group(2)
    ctx_args = m_push.group(3)
    var_name = m_push.group(4)

    ctx_rest_start = m_push.end()
    end_marker = f".id={ctx_id}}}"
    ctx_end = original_js.find(end_marker, ctx_rest_start)
    if ctx_end == -1:
        raise ValueError(f"Fim da função de contexto não encontrado em locales-{locale}.js")
    ctx_tail = original_js[ctx_rest_start : ctx_end + len(end_marker)]

    # Merge missing or Chinese-containing keys into existing modules (including ./record.json when present)
    cjk_re = re.compile(r"[\u4e00-\u9fff]")
    merged_count = 0
    for fname in ["./connection.json", "./fileManager.json", "./framework.json", "./note.json", "./record.json"]:
        if fname in modules and fname in extra_translations:
            mod_id, data = modules[fname]
            for k, v in extra_translations[fname].items():
                cur = data.get(k)
                if k not in data or cur == "" or (isinstance(cur, str) and cjk_re.search(cur)):
                    data[k] = v
                    merged_count += 1

    # Add ./record.json and ./album.json if missing
    if "./record.json" not in cmap and "./record.json" in extra_translations:
        rec_id = 999901
        cmap["./record.json"] = rec_id
        modules["./record.json"] = (rec_id, dict(extra_translations["./record.json"]))
        merged_count += len(extra_translations["./record.json"])
    if "./album.json" not in cmap:
        alb_id = 999902
        cmap["./album.json"] = alb_id
        modules["./album.json"] = (alb_id, {})

    cmap_json = json.dumps(cmap, ensure_ascii=False, separators=(",", ":"))
    parts = [f"{prefix}{ctx_id}:function({ctx_args}){{var {var_name}={cmap_json};{ctx_tail}"]
    for fname, (mod_id, data) in modules.items():
        inner_json = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        js_str_literal = json.dumps(inner_json, ensure_ascii=False)
        parts.append(f",{mod_id}:function(e){{e.exports=JSON.parse({js_str_literal})}}")
    parts.append("}]);")
    rebuilt = "".join(parts)
    print(f"  [locales-{locale}.js] Mescladas/adicionadas {merged_count} traduções ({locale})")
    return rebuilt


# Keep backwards-compatible alias
def patch_locales_ptbr_js(original_js: str, extra_translations: dict) -> str:
    return patch_locales_chunk_js(original_js, extra_translations, "pt_BR")


# ---------------------------------------------------------------------------
# Surgical JS Patching Rules
# ---------------------------------------------------------------------------

def sub_exact(text: str, pattern: str, repl: str, label: str, expected_min: int = 1) -> str:
    new_text, count = re.subn(pattern, repl, text)
    if count < expected_min:
        print(f"  [AVISO] Regra '{label}' encontrou {count} ocorrências (esperado >= {expected_min})")
    else:
        print(f"  [OK] {label}: {count} substituição(ões)")
    return new_text


def patch_pcsuite_files(asar_path: Path, extra_translations: dict, lang: str = "pt_BR") -> dict:
    cfg = get_lang_config(lang)
    loc = cfg["locale"]
    vlang = cfg["vlang"]
    ws = cfg["weekdays_short"]
    wl = cfg["weekdays_long"]
    ms = cfg["months_short"]
    ml = cfg["months_long"]
    ws_js = json.dumps(ws, ensure_ascii=False, separators=(",", ":"))
    ncweek_map_js = json.dumps(
        {"日": ws[0], "一": ws[1], "二": ws[2], "三": ws[3], "四": ws[4], "五": ws[5], "六": ws[6]},
        ensure_ascii=False,
        separators=(",", ":"),
    )
    week_data_js = (
        "weekData=["
        + ",".join(
            f'{{label:"{wl[i]}",labelText:"{ws[i]}",value:{i}}}' for i in range(7)
        )
        + "]"
    )
    weekly_su_sa = ",".join(
        f'{{label:"{ws[i]}",value:"{code}"}}'
        for i, code in enumerate(["SU", "MO", "TU", "WE", "TH", "FR", "SA"])
    )
    rem_common_js = (
        f'[{{label:"{cfg["rem_on_time"]}",value:0}},'
        f'{{label:"{cfg["rem_5m"]}",value:5}},'
        f'{{label:"{cfg["rem_15m"]}",value:15}},'
        f'{{label:"{cfg["rem_30m"]}",value:30}},'
        f'{{label:"{cfg["rem_1h"]}",value:60}},'
        f'{{label:"{cfg["rem_2h"]}",value:120}},'
        f'{{label:"{cfg["rem_1d"]}",value:1440}},'
        f'{{label:"{cfg["rem_2d"]}",value:2880}},'
        f'{{label:"{cfg["rem_3d"]}",value:4320}},'
        f'{{label:"{cfg["rem_1w"]}",value:10080}}]'
    )
    rem_special_js = (
        f'[{{label:"{cfg["rem_same_day"]}",value:0}},'
        f'{{label:"{cfg["rem_1d"]}",value:1440}},'
        f'{{label:"{cfg["rem_2d"]}",value:2880}},'
        f'{{label:"{cfg["rem_3d"]}",value:4320}},'
        f'{{label:"{cfg["rem_1w"]}",value:10080}}]'
    )
    rem_allday_js = (
        f'[{{label:"{cfg["rem_none"]}",value:-1}},'
        f'{{label:"{cfg["rem_same_day"]}",value:0}},'
        f'{{label:"{cfg["rem_1d"]}",value:1440}},'
        f'{{label:"{cfg["rem_2d"]}",value:2880}},'
        f'{{label:"{cfg["rem_3d"]}",value:4320}},'
        f'{{label:"{cfg["rem_1w"]}",value:10080}}]'
    )

    header, base = read_asar_header(asar_path)
    replacements = {}

    def load_str(p):
        return read_asar_entry(asar_path, header, base, p).decode("utf-8")

    # 1. dist/electron/locales/<loc>/framework.json
    print(f"\n--- Patching pcsuite/resources/app.asar ({loc}) ---")
    fw_path = f"dist/electron/locales/{loc}/framework.json"
    fw_data = json.loads(load_str(fw_path))
    fw_added = 0
    for k, v in extra_translations.get("./framework.json", {}).items():
        if k not in fw_data or fw_data[k] == "":
            fw_data[k] = v
            fw_added += 1
    replacements[fw_path] = json.dumps(fw_data, ensure_ascii=False, indent=2).encode("utf-8")
    print(f"  [OK] {fw_path}: +{fw_added} chaves adicionadas")

    # 2. dist/electron/locales-<loc>.js
    lloc_path = f"dist/electron/locales-{loc}.js"
    replacements[lloc_path] = patch_locales_chunk_js(load_str(lloc_path), extra_translations, loc).encode("utf-8")

    # 3. dist/electron/main.js
    main_path = "dist/electron/main.js"
    main_js = load_str(main_path)
    main_js = sub_exact(
        main_js,
        r'setItem\("currentLanguage","zh_CN"\),([a-zA-Z0-9_$.]+)\.setItem\("vLang","vzh_rCN"\)',
        f'setItem("currentLanguage","{loc}"),\\1.setItem("vLang","{vlang}")',
        f"main.js handleExEnv -> {loc}",
    )
    main_js = sub_exact(
        main_js,
        r'this\._isRtl=!1,this\._currentLanguage="zh_CN"',
        f'this._isRtl=!1,this._currentLanguage="{loc}"',
        f"main.js RtlManager default -> {loc}",
    )
    main_js = sub_exact(
        main_js,
        r'"undefined"!=typeof __buildConfig__&&__buildConfig__\.IS_EXPORT\?([a-zA-Z0-9_$]+)\.getLocalesJson\("framework"\):(?:\{\}|null)',
        r'\1.getLocalesJson("framework")',
        "main.js tray/menu/notify getLocalesJson -> always active",
        expected_min=3,
    )
    main_js = sub_exact(
        main_js,
        r'getLocalesJson=e=>\{const t=([a-zA-Z0-9_$.]+)\.getItem\("currentLanguage"\)\|\|"en_US"',
        f'getLocalesJson=e=>{{const t=\\1.getItem("currentLanguage")||"{loc}"',
        f"main.js getLocalesJson fallback -> {loc}",
    )
    for old_lit, new_lit, lbl in cfg["main_literals"]:
        cnt = main_js.count(old_lit)
        if cnt > 0:
            main_js = main_js.replace(old_lit, new_lit)
            print(f"  [OK] {lbl}: {cnt} substituição(ões)")
    replacements[main_path] = main_js.encode("utf-8")

    # Build V2 DOM runtime translator script (active only when currentLanguage === loc)
    dom_translator_js = ""
    dom_dict_file = cfg["dom_dict_file"]
    dom_tpl_file = cfg["dom_template_file"]
    if dom_dict_file.exists() and dom_tpl_file.exists():
        ui_dict = json.loads(dom_dict_file.read_text(encoding="utf-8"))
        tpl = dom_tpl_file.read_text(encoding="utf-8")
        dom_translator_js = "\n" + tpl.replace(
            "__EXACT_DICT_JSON__",
            json.dumps(ui_dict, ensure_ascii=False, separators=(",", ":")),
        )
        print(f"  [OK] V2 DOM Translator ({loc}) preparado com {len(ui_dict)} traduções exatas + regras dinâmicas")
    else:
        print(f"  [AVISO] {dom_dict_file.name} não encontrado; rodando sem V2 DOM Translator")

    # 4. dist/electron/renderer.js, child-window.js, module-share-preview.js
    for bundle in ["dist/electron/renderer.js", "dist/electron/child-window.js", "dist/electron/module-share-preview.js"]:
        txt = load_str(bundle)
        bname = bundle.split("/")[-1]
        txt = sub_exact(
            txt,
            r'function (\w+)\(\)\{if\(![a-zA-Z0-9_$]+\)return"zh_CN";const ([a-zA-Z0-9_$]+)=([a-zA-Z0-9_$.]+)\.getItem\("currentLanguage"\);return \2\|\|([a-zA-Z0-9_$]+)\(\)\}',
            f'function \\1(){{const \\2=\\3.getItem("currentLanguage")||"{loc}";if(typeof window!=="undefined")window.__vivoCurrentLang=\\2;return \\2}}',
            f"{bname} getDefaultLanguage -> currentLanguage || {loc}",
        )
        txt = sub_exact(
            txt,
            r'this\.log\.info\("chooseLanguage:",([a-zA-Z0-9_$]+)\),',
            r'this.log.info("chooseLanguage:",\1),(typeof window!=="undefined"&&(window.__vivoCurrentLang=\1)),',
            f"{bname} chooseLanguage -> sync window.__vivoCurrentLang",
            expected_min=0,
        )
        txt = sub_exact(
            txt,
            r'const ([a-zA-Z0-9_$]+)=[a-zA-Z0-9_$]+\?([a-zA-Z0-9_$]+)\(\):"zh_CN",([a-zA-Z0-9_$]+)=new ([a-zA-Z0-9_$.]+)\(\{locale:\1,fallbackLocale:[a-zA-Z0-9_$]+\?"en_US":"zh_CN",messages:\{\}\}\)',
            r'const \1=\2(),\3=new \4({locale:\1,fallbackLocale:"en_US",messages:{}})',
            f"{bname} VueI18n init -> use getDefaultLanguage & en_US fallback",
        )
        txt = sub_exact(
            txt,
            r'setItem\("currentLanguage","zh_CN"\),([a-zA-Z0-9_$.]+)\.setItem\("vLang","vzh_rCN"\)',
            f'setItem("currentLanguage","{loc}"),\\1.setItem("vLang","{vlang}")',
            f"{bname} handleExEnv -> {loc}",
        )
        txt = sub_exact(
            txt,
            r'this\._isRtl=!1,this\._currentLanguage="zh_CN"',
            f'this._isRtl=!1,this._currentLanguage="{loc}"',
            f"{bname} RtlManager default -> {loc}",
        )
        txt = sub_exact(
            txt,
            r'lang:null!==\(([a-zA-Z0-9_$]+)=([a-zA-Z0-9_$.]+)\.getItem\("currentLanguage"\)\)&&void 0!==\1\?\1:"zh_CN"',
            f'lang:null!==(\\1=\\2.getItem("currentLanguage"))&&void 0!==\\1?\\1:"{loc}"',
            f"{bname} store default lang -> {loc}",
        )
        txt = sub_exact(
            txt,
            r'weekData=\[\{label:"星期日",labelText:"日",value:0\},\{label:"星期一",labelText:"一",value:1\},\{label:"星期二",labelText:"二",value:2\},\{label:"星期三",labelText:"三",value:3\},\{label:"星期四",labelText:"四",value:4\},\{label:"星期五",labelText:"五",value:5\},\{label:"星期六",labelText:"六",value:6\}\]',
            week_data_js,
            f"{bname} weekData -> {ws[0]}..{ws[6]}",
        )
        if bname == "renderer.js":
            txt = sub_exact(
                txt,
                r'l\.sys\.isEx\?a\("v-list-item",\{staticClass:"select-item",attrs:\{title:l\.\$t\("framework\.setDigCommonListTitle3"\)\}\}',
                r'!0?a("v-list-item",{staticClass:"select-item",attrs:{title:l.$t("framework.setDigCommonListTitle3")}}',
                "renderer.js unlock Settings language dropdown",
            )
            txt = sub_exact(
                txt,
                r'\["日","一","二","三","四","五","六"\]',
                ws_js,
                f"renderer.js Calendar weekday headers -> {ws[0]}..{ws[6]}",
            )
            txt = sub_exact(
                txt,
                r'const c=\[\{label:"准时",value:0\},\{label:"5分钟前",value:5\},\{label:"15分钟前",value:15\},\{label:"30分钟前",value:30\},\{label:"1小时前",value:60\},\{label:"2小时前",value:120\},\{label:"1天前",value:1440\},\{label:"2天前",value:2880\},\{label:"3天前",value:4320\},\{label:"1周前",value:10080\}\],d=\[\{label:"无",value:-1\},\{label:"当天",value:0\},\{label:"1天前",value:1440\},\{label:"2天前",value:2880\},\{label:"3天前",value:4320\},\{label:"1周前",value:10080\}\]',
                f"const c={rem_common_js},d={rem_allday_js}",
                f"renderer.js default reminder options -> {cfg['short']}",
            )
        if dom_translator_js:
            txt = txt + dom_translator_js
            print(f"  [OK] {bname} V2 DOM Translator injetado")
        replacements[bundle] = txt.encode("utf-8")

    # 5. Layout polish: isExportLang getters so non-Chinese buttons/cards don't clip
    for layout_file in [
        "dist/electron/127.js",
        "dist/electron/128.js",
        "dist/electron/144.js",
        "dist/electron/components-connection.js",
    ]:
        txt = load_str(layout_file)
        bname = layout_file.split("/")[-1]
        txt = sub_exact(
            txt,
            r'!\("undefined"==typeof window\|\|!window\.__buildConfig__\|\|!window\.__buildConfig__\.IS_EXPORT\)&&"zh_CN"!==this\.(lang|localeLang)',
            r'"zh_CN"!==this.\1',
            f"{bname} isExportLang layout fix (window.__buildConfig__)",
            expected_min=0,
        )
        txt = sub_exact(
            txt,
            r'get isExportLang\(\)\{return this\.isExport&&"zh_CN"!==this\.lang\}',
            r'get isExportLang(){return"zh_CN"!==this.lang}',
            f"{bname} isExportLang layout fix (this.isExport)",
            expected_min=0,
        )
        if bname == "128.js":
            txt = sub_exact(
                txt,
                r'\["日","一","二","三","四","五","六"\]',
                ws_js,
                f"128.js Calendar weekday headers -> {ws[0]}..{ws[6]}",
            )
            txt = sub_exact(
                txt,
                r'setNlDay\(e,t\)\{let i="";',
                r'setNlDay(e,t){if(typeof window!=="undefined"&&window.__vivoCurrentLang&&window.__vivoCurrentLang!=="zh_CN")return"";let i="";',
                "128.js Hide Chinese lunar day subtitles in non-zh_CN",
            )
            txt = sub_exact(
                txt,
                r'ncWeek:([a-zA-Z0-9_$]+)\.ncWeek\.substring\(2\)',
                f'ncWeek:({ncweek_map_js}[\\1.ncWeek.substring(2)]||\\1.ncWeek.substring(2))',
                f"128.js ncWeek -> {ws[0]}..{ws[6]}",
            )
            txt = sub_exact(
                txt,
                r'label:t\.cityTimeZone\?`\$\{t\.cityTimeZone\}/\(\$\{t\.summerTime\}\)`\:t\.summerTime',
                r'label:t.timeZoneID?`${t.timeZoneID.split("/").pop().replace(/_/g," ")}/(${t.summerTime})`:(t.cityTimeZone?`${t.cityTimeZone}/(${t.summerTime})`:t.summerTime)',
                "128.js timezone city label -> Latin",
            )
        replacements[layout_file] = txt.encode("utf-8")

    # 6. Note editor (TinyMCE) & Note toolbar polish
    txt_126 = load_str("dist/electron/126.js")
    txt_126 = sub_exact(
        txt_126,
        r't\.isExport\|\|\(this\.editorConfig\.language="zh_CN_in",t\.fire\("VnoteSetLang",\{code:"zh_CN_in"\}\)\)',
        f't.isExport||(this.editorConfig.language="{cfg["tinymce_lang"]}",t.fire("VnoteSetLang",{{code:"{cfg["tinymce_lang"]}"}}))',
        f"126.js TinyMCE editor language -> {cfg['tinymce_lang']}",
    )
    txt_126 = sub_exact(
        txt_126,
        r'\["日","一","二","三","四","五","六"\]',
        ws_js,
        f"126.js weekday array -> {ws[0]}..{ws[6]}",
    )
    replacements["dist/electron/126.js"] = txt_126.encode("utf-8")

    # 6b. Calendar Month (158.js), Week (147.js), Year (171.js), Agenda (140.js) & Todo (133/134) views
    for cal_file in ["dist/electron/158.js", "dist/electron/147.js"]:
        ct = load_str(cal_file)
        cb = cal_file.split("/")[-1]
        ct = sub_exact(
            ct,
            r'locale:"zh-cn"',
            f'locale:"{cfg["fc_locale"]}"',
            f"{cb} FullCalendar locale -> {cfg['fc_locale']}",
        )
        ct = sub_exact(
            ct,
            r'setNlDay\(e,t\)\{let ([a-zA-Z0-9_$]+)="";',
            r'setNlDay(e,t){if(typeof window!=="undefined"&&window.__vivoCurrentLang&&window.__vivoCurrentLang!=="zh_CN")return"";let \1="";',
            f"{cb} Hide Chinese lunar day subtitles in non-zh_CN",
        )
        ct = sub_exact(
            ct,
            r'ncWeek:([a-zA-Z0-9_$]+)\.ncWeek\.substring\(2\)',
            f'ncWeek:({ncweek_map_js}[\\1.ncWeek.substring(2)]||\\1.ncWeek.substring(2))',
            f"{cb} ncWeek -> {ws[0]}..{ws[6]}",
        )
        replacements[cal_file] = ct.encode("utf-8")

    for wk_file in ["dist/electron/140.js", "dist/electron/171.js", "dist/electron/133.js", "dist/electron/134.js", "dist/electron/app-modules-note.js"]:
        wt = load_str(wk_file)
        wb = wk_file.split("/")[-1]
        wt = sub_exact(
            wt,
            r'\["日","一","二","三","四","五","六"\]',
            ws_js,
            f"{wb} weekday array -> {ws[0]}..{ws[6]}",
        )
        replacements[wk_file] = wt.encode("utf-8")

    txt_165 = load_str("dist/electron/165.js")
    txt_165 = sub_exact(
        txt_165,
        r't\.default=\(\)=>\(\{language:"zh_CN",',
        f't.default=()=>({{language:"{cfg["tinymce_lang"]}",',
        f"165.js TinyMCE default config -> {cfg['tinymce_lang']}",
    )
    replacements["dist/electron/165.js"] = txt_165.encode("utf-8")

    txt_tb = load_str("dist/electron/note-toolbar.js")
    txt_tb = sub_exact(
        txt_tb,
        r'get isCn\(\)\{return!\(this\.isExport&&this\.\$i18n&&this\.\$i18n\.locale\)\|\|\["zh_CN"\]\.includes\(this\.\$i18n\.locale\)\}',
        r'get isCn(){return!(this.$i18n&&this.$i18n.locale)||["zh_CN"].includes(this.$i18n.locale)}',
        "note-toolbar.js isCn ($i18n)",
    )
    txt_tb = sub_exact(
        txt_tb,
        r'!\("undefined"!=typeof window&&window\.__buildConfig__&&window\.__buildConfig__\.IS_EXPORT&&this\.lang\)\|\|\["zh_CN"\]\.includes\(this\.lang\)',
        r'!this.lang||["zh_CN"].includes(this.lang)',
        "note-toolbar.js isCn (this.lang)",
    )
    txt_tb = sub_exact(
        txt_tb,
        r'get isCn\(\)\{return!\(this\.isExport&&([a-zA-Z0-9_$.]+)\.state\.common&&\1\.state\.common\.lang\)\|\|\["zh_CN"\]\.includes\(\1\.state\.common\.lang\)\}',
        r'get isCn(){return!(\1.state.common&&\1.state.common.lang)||["zh_CN"].includes(\1.state.common.lang)}',
        "note-toolbar.js isCn (store)",
    )
    replacements["dist/electron/note-toolbar.js"] = txt_tb.encode("utf-8")

    txt_ac = load_str("dist/electron/app-components.js")
    txt_ac = sub_exact(
        txt_ac,
        r'!\("undefined"!=typeof window&&window\.__buildConfig__&&window\.__buildConfig__\.IS_EXPORT&&([a-zA-Z0-9_$.]+)\.state\.common&&\1\.state\.common\.lang\)\|\|\["zh_CN"\]\.includes\(\1\.state\.common\.lang\)',
        r'!(\1.state.common&&\1.state.common.lang)||["zh_CN"].includes(\1.state.common.lang)',
        "app-components.js isCn",
    )
    weeks_ac_js = f'weeks:{{sun:"{ws[0]}",mon:"{ws[1]}",tue:"{ws[2]}",wed:"{ws[3]}",thu:"{ws[4]}",fri:"{ws[5]}",sat:"{ws[6]}"}}'
    months_ac_js = (
        f'months:{{jan:"{ms[0]}",feb:"{ms[1]}",mar:"{ms[2]}",apr:"{ms[3]}",may:"{ms[4]}",jun:"{ms[5]}",'
        f'jul:"{ms[6]}",aug:"{ms[7]}",sep:"{ms[8]}",oct:"{ms[9]}",nov:"{ms[10]}",dec:"{ms[11]}"}}'
    )
    month_long_js = ",".join(f'month{i+1}:"{ml[i]}"' for i in range(12))
    txt_ac = sub_exact(
        txt_ac,
        r'weeks:\{sun:"Sun",mon:"Mon",tue:"Tue",wed:"Wed",thu:"Thu",fri:"Fri",sat:"Sat"\},months:\{jan:"Jan",feb:"Feb",mar:"Mar",apr:"Apr",may:"May",jun:"Jun",jul:"Jul",aug:"Aug",sep:"Sep",oct:"Oct",nov:"Nov",dec:"Dec"\}',
        f"{weeks_ac_js},{months_ac_js}",
        f"app-components.js la.datepicker weeks/months -> {cfg['short']}",
    )
    txt_ac = sub_exact(
        txt_ac,
        r'month1:"January",month2:"February",month3:"March",month4:"April",month5:"May",month6:"June",month7:"July",month8:"August",month9:"September",month10:"October",month11:"November",month12:"December"',
        month_long_js,
        f"app-components.js la.datepicker month names -> {cfg['short']}",
    )
    replacements["dist/electron/app-components.js"] = txt_ac.encode("utf-8")

    # 6c. Calendar Event/Todo Editor (8.js), Countdown DatePicker (130.js) & Calendar Utils (app-modules.js)
    txt_8 = load_str("dist/electron/8.js")
    txt_8 = sub_exact(txt_8, r'a\("span",\[e\._v\("年"\)\]\)', r'a("span",[e._v("/")])', "8.js datepicker year separator -> /")
    txt_8 = sub_exact(
        txt_8,
        r'a\("span",\{directives:\[\{name:"show",rawName:"v-show",value:!e\.lunar,expression:"!lunar"\}\]\},\[e\._v\("月"\)\]\)',
        r'a("span",{directives:[{name:"show",rawName:"v-show",value:!e.lunar,expression:"!lunar"}]},[e._v("/")])',
        "8.js datepicker month separator -> /",
    )
    txt_8 = sub_exact(
        txt_8,
        r'a\("span",\{directives:\[\{name:"show",rawName:"v-show",value:!e\.lunar,expression:"!lunar"\}\]\},\[e\._v\("日"\)\]\)',
        r'a("span",{directives:[{name:"show",rawName:"v-show",value:!e.lunar,expression:"!lunar"}]},[e._v(" ")])',
        "8.js datepicker day separator -> space",
    )
    txt_8 = sub_exact(
        txt_8,
        r'weekly:"周"\+r\.calendar\.nStr1\[e\.day\(\)\]',
        f"weekly:{ws_js}[e.day()]",
        f"8.js datepicker compact weekday -> {ws[0]}..{ws[6]}",
    )
    txt_8 = sub_exact(
        txt_8,
        r'this\.name=`\$\{a\.year\}年\$\{a\.month\}月\$\{a\.date\}日\$\{a\.weekly\}`',
        r'this.name=`${a.year}/${a.month}/${a.date} ${a.weekly}`',
        "8.js end-repeat date format -> YYYY/MM/DD",
    )
    txt_8 = sub_exact(
        txt_8,
        r'get priorityOptions\(\)\{return\[\{label:"无",value:0\},\{label:"高",value:3\},\{label:"中",value:2\},\{label:"低",value:1\}\]\}',
        f'get priorityOptions(){{return[{{label:"{cfg["prio_none"]}",value:0}},{{label:"{cfg["prio_high"]}",value:3}},{{label:"{cfg["prio_med"]}",value:2}},{{label:"{cfg["prio_low"]}",value:1}}]}}',
        f"8.js priorityOptions -> {cfg['short']}",
    )
    txt_8 = sub_exact(
        txt_8,
        r'this\.commonList=\[\{label:"准时",value:0\},\{label:"5分钟前",value:5\},\{label:"15分钟前",value:15\},\{label:"30分钟前",value:30\},\{label:"1小时前",value:60\},\{label:"2小时前",value:120\},\{label:"1天前",value:1440\},\{label:"2天前",value:2880\},\{label:"3天前",value:4320\},\{label:"1周前",value:10080\}\],this\.commonList2=\[\{label:"准时",value:0\},\{label:"5分钟前",value:5\},\{label:"15分钟前",value:15\},\{label:"30分钟前",value:30\},\{label:"1小时前",value:60\},\{label:"2小时前",value:120\},\{label:"1天前",value:1440\},\{label:"2天前",value:2880\},\{label:"3天前",value:4320\},\{label:"1周前",value:10080\}\],this\.specialList=\[\{label:"当天",value:0\},\{label:"1天前",value:1440\},\{label:"2天前",value:2880\},\{label:"3天前",value:4320\},\{label:"1周前",value:10080\}\]',
        f"this.commonList={rem_common_js},this.commonList2={rem_common_js},this.specialList={rem_special_js}",
        f"8.js reminder option lists -> {cfg['short']}",
    )
    txt_8 = sub_exact(txt_8, r'"无提醒"', f'"{cfg["rem_no_alarm"]}"', f"8.js no-reminder label -> {cfg['rem_no_alarm']}")
    txt_8 = sub_exact(txt_8, r'this\.freqName="天"', f'this.freqName="{cfg["freq_day"]}"', f"8.js freqName default -> {cfg['freq_day']}")
    fl = cfg["freq_list"]
    txt_8 = sub_exact(
        txt_8,
        r'this\.freqList=\[\{label:"天",value:"DAILY"\},\{label:"周",value:"WEEKLY"\},\{label:"月",value:"MONTHLY"\},\{label:"年",value:"YEARLY"\}\]',
        f'this.freqList=[{{label:"{fl[0]}",value:"DAILY"}},{{label:"{fl[1]}",value:"WEEKLY"}},{{label:"{fl[2]}",value:"MONTHLY"}},{{label:"{fl[3]}",value:"YEARLY"}}]',
        f"8.js freqList -> {cfg['short']}",
    )
    txt_8 = sub_exact(
        txt_8,
        r'this\.calList=\[\{label:"不重复",value:""\},\{label:"每月",value:"FREQ=MONTHLY;BYMONTHDAY="\+t\.date\(\)\},\{label:"每年",value:"FREQ=YEARLY"\}\]',
        f'this.calList=[{{label:"{cfg["rep_none"]}",value:""}},{{label:"{cfg["rep_monthly"]}",value:"FREQ=MONTHLY;BYMONTHDAY="+t.date()}},{{label:"{cfg["rep_yearly"]}",value:"FREQ=YEARLY"}}]',
        f"8.js Days Matter repeat options -> {cfg['short']}",
    )
    txt_8 = sub_exact(
        txt_8,
        r'let t=\[\{label:this\.isTodo\?"一次性待办":"一次性日程",value:""\}\];',
        f'let t=[{{label:this.isTodo?"{cfg["rep_once_todo"]}":"{cfg["rep_once_event"]}",value:""}}];',
        f"8.js one-time event/todo label -> {cfg['short']}",
    )
    ord_expr = f'${{i}}{cfg["rep_ord_suffix"]}' if cfg["rep_ord_suffix"] else '${["","1st","2nd","3rd","4th","5th"][i]||i}'
    txt_8 = sub_exact(
        txt_8,
        r'o<=7&&\(0==o&&t\.push\(\{label:"每天",value:"FREQ=DAILY"\}\),0==o&&\["日","六"\]\.indexOf\(a\)<0&&t\.push\(\{label:"工作日\(周一至周五\)",value:"FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR"\}\),t\.push\(\{label:"每周"\+\(0==o\?`\(周\$\{a\}\)`\:""\),value:"FREQ=WEEKLY;BYDAY="\+s\}\)\),t\.push\(\{label:"每月"\+\(0==o\?`\(\$\{e\.date\(\)\}日\)`\:""\),value:"FREQ=MONTHLY;BYMONTHDAY="\+e\.date\(\)\}\),0==o&&\(t\.push\(\{label:`每月\(第\$\{r\.calendar\.nStr1\[i\]\}个周\$\{a\}\)`,value:`FREQ=MONTHLY;BYDAY=\$\{i\}\$\{s\}`\}\),t\.push\(\{label:"每月底\(公历每月最后一日\)",value:"FREQ=MONTHLY;BYMONTHDAY=-1"\}\)\)\}const\{IMonthCn:n,IDayCn:l\}=r\.calendar\.solar2lunar\(e\.year\(\),e\.month\(\)\+1,e\.date\(\)\);t\.push\(\{label:"每年"\+\(0==o\?`\(\$\{e\.format\("MM月DD日"\)\}\)`\:""\),value:"FREQ=YEARLY"\}\),t\.push\(\{label:"农历每年"\+\(0==o\?`\(\$\{n\}\$\{l\}\)`\:""\),value:"lunar"\}\)\}return t\.push\(\{label:"自定义",value:"custom"\}\),t',
        (
            f'o<=7&&(0==o&&t.push({{label:"{cfg["rep_daily"]}",value:"FREQ=DAILY"}}),'
            f'0==o&&["日","六"].indexOf(a)<0&&t.push({{label:"{cfg["rep_workdays"]}",value:"FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR"}}),'
            f't.push({{label:"{cfg["rep_weekly"]}"+(0==o?` (${{{ws_js}[e.day()]}})`:""),value:"FREQ=WEEKLY;BYDAY="+s}})),'
            f't.push({{label:"{cfg["rep_monthly"]}"+(0==o?` ({cfg["rep_day_prefix"]}${{e.date()}})`:""),value:"FREQ=MONTHLY;BYMONTHDAY="+e.date()}}),'
            f'0==o&&(t.push({{label:`{cfg["rep_monthly"]} ({ord_expr} ${{{ws_js}[e.day()]}})`,value:`FREQ=MONTHLY;BYDAY=${{i}}${{s}}`}}),'
            f't.push({{label:"{cfg["rep_month_end"]}",value:"FREQ=MONTHLY;BYMONTHDAY=-1"}}))}}'
            f'const{{IMonthCn:n,IDayCn:l}}=r.calendar.solar2lunar(e.year(),e.month()+1,e.date());'
            f't.push({{label:"{cfg["rep_yearly"]}"+(0==o?` (${{e.format("{cfg["rep_date_fmt"]}")}})`:""),value:"FREQ=YEARLY"}}),'
            f't.push({{label:"{cfg["rep_lunar_yearly"]}"+(0==o?` (${{n}}${{l}})`:""),value:"lunar"}})}}'
            f'return t.push({{label:"{cfg["rep_custom"]}",value:"custom"}}),t'
        ),
        f"8.js getCalList repeat options -> {cfg['short']}",
    )
    txt_8 = sub_exact(
        txt_8,
        r'case"WEEKLY":this\.freqName="周",i\+='
        r'";BYDAY="\+e\.BYDAY\.toString\(\);break;case"MONTHLY":this\.freqName="月",',
        f'case"WEEKLY":this.freqName="{cfg["freq_week"]}",i+=";BYDAY="+e.BYDAY.toString();break;case"MONTHLY":this.freqName="{cfg["freq_month"]}",',
        f"8.js freqName weekly/monthly -> {cfg['short']}",
    )
    txt_8 = sub_exact(
        txt_8,
        r'case"YEARLY":this\.freqName="年"\}return this\.value\.rule=i,this\.calList\.filter\(e=>e\.value==i\)\.length>0\?this\.ruleValue=i:this\.ruleValue="custom",`日程将\$\{l\.formatRepeatRule\(e\)\}重复`',
        f'case"YEARLY":this.freqName="{cfg["freq_year"]}"}}return this.value.rule=i,this.calList.filter(e=>e.value==i).length>0?this.ruleValue=i:this.ruleValue="custom",{cfg["rep_summary_tpl"]}',
        f"8.js freqName yearly & summary -> {cfg['short']}",
    )
    txt_8 = sub_exact(txt_8, r'this\.name="永不"', f'this.name="{cfg["rep_never"]}"', f"8.js end-repeat -> {cfg['rep_never']}")
    rn = cfg["rep_nums"]
    txt_8 = sub_exact(
        txt_8,
        r'this\.typeList=\[\{label:"日期",value:"BYMONTHDAY"\},\{label:"星期",value:"BYDAY"\}\],this\.numList=\[\{label:"第一个",value:1\},\{label:"第二个",value:2\},\{label:"第三个",value:3\},\{label:"第四个",value:4\},\{label:"第五个",value:5\},\{label:"最后一个",value:-1\}\]',
        f'this.typeList=[{{label:"{cfg["rep_type_date"]}",value:"BYMONTHDAY"}},{{label:"{cfg["rep_type_weekday"]}",value:"BYDAY"}}],this.numList=[{{label:"{rn[0]}",value:1}},{{label:"{rn[1]}",value:2}},{{label:"{rn[2]}",value:3}},{{label:"{rn[3]}",value:4}},{{label:"{rn[4]}",value:5}},{{label:"{rn[5]}",value:-1}}]',
        f"8.js monthly custom repeat lists -> {cfg['short']}",
    )
    txt_8 = sub_exact(
        txt_8,
        r'this\.weeklyList=\[\{label:"周日",value:"SU"\},\{label:"周一",value:"MO"\},\{label:"周二",value:"TU"\},\{label:"周三",value:"WE"\},\{label:"周四",value:"TH"\},\{label:"周五",value:"FR"\},\{label:"周六",value:"SA"\}\]',
        f"this.weeklyList=[{weekly_su_sa}]",
        f"8.js weeklyList -> {ws[0]}..{ws[6]}",
    )
    txt_8 = sub_exact(txt_8, r'\.join\("、"\)', r'.join(", ")', "8.js list separator -> comma")
    replacements["dist/electron/8.js"] = txt_8.encode("utf-8")

    txt_130 = load_str("dist/electron/130.js")
    txt_130 = sub_exact(
        txt_130,
        r'a\("span",\{class:t\.lunar\?"textCss textCss-lun":"textCss"\},\[t\._v\("年"\)\]\)',
        r'a("span",{class:t.lunar?"textCss textCss-lun":"textCss"},[t._v("/")])',
        "130.js datepicker year separator -> /",
    )
    txt_130 = sub_exact(
        txt_130,
        r'a\("span",\{class:t\.lunar\?"textCss textCss-lun":"textCss"\},\[t\._v\("月"\)\]\)',
        r'a("span",{class:t.lunar?"textCss textCss-lun":"textCss"},[t._v("/")])',
        "130.js datepicker month separator -> /",
    )
    txt_130 = sub_exact(
        txt_130,
        r'a\("span",\{directives:\[\{name:"show",rawName:"v-show",value:!t\.lunar,expression:"!lunar"\}\],staticClass:"textCss"\},\[t\._v\("日"\)\]\)',
        r'a("span",{directives:[{name:"show",rawName:"v-show",value:!t.lunar,expression:"!lunar"}],staticClass:"textCss"},[t._v("")])',
        "130.js datepicker day separator -> empty",
    )
    txt_130 = sub_exact(
        txt_130,
        r'label:e\.cityTimeZone\?`\$\{e\.cityTimeZone\}/\(\$\{e\.summerTime\}\)`\:e\.summerTime',
        r'label:e.timeZoneID?`${e.timeZoneID.split("/").pop().replace(/_/g," ")}/(${e.summerTime})`:(e.cityTimeZone?`${e.cityTimeZone}/(${e.summerTime})`:e.summerTime)',
        "130.js timezone city label -> Latin",
    )
    replacements["dist/electron/130.js"] = txt_130.encode("utf-8")

    txt_am = load_str("dist/electron/app-modules.js")
    txt_am = sub_exact(
        txt_am,
        r'label:t\.cityTimeZone\?`\$\{t\.cityTimeZone\}/\(\$\{t\.summerTime\}\)`\:t\.summerTime',
        r'label:t.timeZoneID?`${t.timeZoneID.split("/").pop().replace(/_/g," ")}/(${t.summerTime})`:(t.cityTimeZone?`${t.cityTimeZone}/(${t.summerTime})`:t.summerTime)',
        "app-modules.js timezone city label -> Latin",
    )
    txt_am = sub_exact(
        txt_am,
        r't\.weeklyList=\[\{label:"周日",value:"SU"\},\{label:"周一",value:"MO"\},\{label:"周二",value:"TU"\},\{label:"周三",value:"WE"\},\{label:"周四",value:"TH"\},\{label:"周五",value:"FR"\},\{label:"周六",value:"SA"\},\{label:"工作日\(周一至周五\)",value:"MO,TU,WE,TH,FR"\},\{label:"周末",value:"SU,SA"\},\{label:"自然日",value:""\}\]',
        f't.weeklyList=[{weekly_su_sa},{{label:"{cfg["rep_workdays"]}",value:"MO,TU,WE,TH,FR"}},{{label:"{cfg["rep_weekend"]}",value:"SU,SA"}},{{label:"{cfg["rep_natural_day"]}",value:""}}]',
        f"app-modules.js weeklyList -> {cfg['short']}",
    )
    txt_am = sub_exact(
        txt_am,
        r'switch\(e\)\{case 0:return a\?"当天"\+i:"准时";case 5:return"5分钟前";case 15:return"15分钟前";case 30:return"30分钟前";case 60:return"1小时前";case 120:return"2小时前";case 1440:return"1天前"\+i;case 2880:return"2天前"\+i;case 4320:return"3天前"\+i;case 10080:return"1周前"\+i;',
        (
            f'switch(e){{case 0:return a?"{cfg["rem_same_day"]} "+i:"{cfg["rem_on_time"]}";'
            f'case 5:return"{cfg["rem_5m"]}";case 15:return"{cfg["rem_15m"]}";case 30:return"{cfg["rem_30m"]}";'
            f'case 60:return"{cfg["rem_1h"]}";case 120:return"{cfg["rem_2h"]}";'
            f'case 1440:return"{cfg["rem_1d"]}"+(i?" "+i:"");case 2880:return"{cfg["rem_2d"]}"+(i?" "+i:"");'
            f'case 4320:return"{cfg["rem_3d"]}"+(i?" "+i:"");case 10080:return"{cfg["rem_1w"]}"+(i?" "+i:"");'
        ),
        f"app-modules.js formatReminder -> {cfg['short']}",
    )
    txt_am = sub_exact(
        txt_am,
        r'return a>0&&o\.push\(a\+"天"\),n>0&&o\.push\(n\+"小时"\),\(r>0\|\|0===a&&0===n\)&&o\.push\(r\+"分钟"\),o\.join\(""\)\+"前"\|\|!1',
        f'return a>0&&o.push(a+"d "),n>0&&o.push(n+"h "),(r>0||0===a&&0===n)&&o.push(r+"min"),o.join("").trim()+"{cfg["rem_before_suffix"]}"||!1',
        f"app-modules.js getReminderExce -> {cfg['short']}",
    )
    txt_am = sub_exact(
        txt_am,
        r'case"DAILY":r\+=`每\$\{i\}天`;break;case"WEEKLY":r\+=`每\$\{i\}周`,r\+=`\(\$\{t\.formatWeekly\(e\.BYDAY\)\.join\("、"\)\}\)`;break;case"MONTHLY":r\+=`每\$\{i\}月`,"BYMONTHDAY"===e\.type\?r\+=`\(\$\{e\.BYMONTHDAY\.map\(e=>e\+"日"\)\.join\("、"\)\}\)`:'
        r'"BYDAY"===e\.type&&\(r\+="\(",-1===e\.num\?r\+="最后一个":r\+=`第\$\{n\.calendar\.nStr1\[e\.num\]\}个`,r\+=o\(e\.weekly\)\+"\)"\);break;default:r\+=`每\$\{i\}年`',
        (
            f'case"DAILY":r+={cfg["rep_rule_daily"]};break;'
            f'case"WEEKLY":r+={cfg["rep_rule_weekly"]},r+=` (${{t.formatWeekly(e.BYDAY).join(", ")}})`;break;'
            f'case"MONTHLY":r+={cfg["rep_rule_monthly"]},"BYMONTHDAY"===e.type?r+=` ({cfg["rep_day_prefix"]}${{e.BYMONTHDAY.join(", ")}})`:'
            f'"BYDAY"===e.type&&(r+=" (",(-1===e.num?r+={cfg["rep_rule_last"]}:r+={cfg["rep_rule_nth"]}),r+=o(e.weekly)+")");break;'
            f'default:r+={cfg["rep_rule_yearly"]}'
        ),
        f"app-modules.js formatRepeatRule -> {cfg['short']}",
    )
    txt_am = sub_exact(
        txt_am,
        r's=\[\{label:"周日",value:"SU"\},\{label:"周一",value:"MO"\},\{label:"周二",value:"TU"\},\{label:"周三",value:"WE"\},\{label:"周四",value:"TH"\},\{label:"周五",value:"FR"\},\{label:"周六",value:"SA"\},\{label:"工作日\(周一至周五\)",value:"MO,TU,WE,TH,FR"\}',
        f's=[{weekly_su_sa},{{label:"{cfg["rep_workdays"]}",value:"MO,TU,WE,TH,FR"}}',
        f"app-modules.js formatWeekly map -> {ws[0]}..{ws[6]}",
    )
    replacements["dist/electron/app-modules.js"] = txt_am.encode("utf-8")

    # 7. Default lang fallbacks in 163.js and webviewPreload.js
    txt_163 = load_str("dist/electron/163.js")
    txt_163 = sub_exact(txt_163, r'lang:this\.lang\|\|"zh_CN"', f'lang:this.lang||"{loc}"', f"163.js fallback -> {loc}")
    replacements["dist/electron/163.js"] = txt_163.encode("utf-8")

    txt_wv = load_str("dist/electron/webviewPreload.js")
    txt_wv = sub_exact(txt_wv, r'lang:"zh_CN"', f'lang:"{loc}"', f"webviewPreload.js default -> {loc}")
    if dom_translator_js:
        txt_wv = txt_wv + dom_translator_js
        print("  [OK] webviewPreload.js V2 DOM Translator injetado")
    replacements["dist/electron/webviewPreload.js"] = txt_wv.encode("utf-8")

    # 8. Translate HTML titles & splash/loading screens
    for hpath, pairs in cfg["html_patches"].items():
        try:
            htxt = load_str(hpath)
            changed = 0
            for old_s, new_s in pairs:
                if old_s in htxt:
                    htxt = htxt.replace(old_s, new_s)
                    changed += 1
            if changed:
                replacements[hpath] = htxt.encode("utf-8")
                print(f"  [OK] {hpath}: {changed} substituição(ões)")
        except KeyError:
            pass

    return replacements


def patch_vivocontrol_files(asar_path: Path, lang: str = "pt_BR") -> dict:
    cfg = get_lang_config(lang)
    loc = cfg["locale"]
    vlang = cfg["vlang"]
    print(f"\n--- Patching vivoControl/resources/app.asar ({loc} / {vlang}) ---")
    header, base = read_asar_header(asar_path)
    replacements = {}
    for p in ["dist/main.js", "dist/renderer.js"]:
        txt = read_asar_entry(asar_path, header, base, p).decode("utf-8")
        txt = sub_exact(
            txt,
            r'getRenderI18nDefaultLocale=function\(\)\{return"(?:vzh_rCN|vpt_rBR|vus)"\}',
            f'getRenderI18nDefaultLocale=function(){{return"{vlang}"}}',
            f"vivoControl/{p} getRenderI18nDefaultLocale -> {vlang}",
        )
        txt = sub_exact(
            txt,
            r'defaultLangData=\{lang:"(?:vzh_rCN|vpt_rBR|vus)",isRtl:!1,language:"(?:zh_CN|pt_BR|en_US)",isRtlSysEnv:!1\}',
            f'defaultLangData={{lang:"{vlang}",isRtl:!1,language:"{loc}",isRtlSysEnv:!1}}',
            f"vivoControl/{p} defaultLangData -> {vlang}/{loc}",
        )
        replacements[p] = txt.encode("utf-8")
    return replacements


def patch_qt_binary_locale(src_path: Path, dst_path: Path, target_locale: bytes = b"pt-PT") -> bool:
    """
    Switches the default fallback locale ('zh-CN' / 'pt-PT' / 'en-US', exact 5-byte match)
    inside vivoScreen.exe, PCMode.exe, and vCamera_core.dll so Qt loads the
    built-in official :/translations/win/<target_locale>.qm resource.
    """
    assert len(target_locale) == 5, "Target locale must be exactly 5 ASCII bytes"
    data = bytearray(src_path.read_bytes())
    m = re.search(rb"(LanguageManager\.cpp\x00{1,32})(zh-CN|pt-PT|en-US)(\x00)", data)
    if not m:
        print(f"  [AVISO] Padrão LanguageManager.cpp/<locale> não encontrado em {src_path.name}")
        return False
    cur_loc = m.group(2)
    if cur_loc == target_locale:
        print(f"  [OK] {src_path.name} já está em {target_locale.decode()}")
        dst_path.write_bytes(bytes(data))
        return True
    loc_start = m.start() + len(m.group(1))
    data[loc_start : loc_start + 5] = target_locale
    assert len(data) == src_path.stat().st_size
    dst_path.write_bytes(bytes(data))
    print(f"  [OK] {src_path.name}: LanguageManager fallback '{cur_loc.decode()}' -> '{target_locale.decode()}' @{hex(loc_start)}")
    return True


def validate_js_with_node(replacements: dict, label: str):
    node_exe = shutil.which("node")
    if not node_exe:
        print(f"  [INFO] Node.js não encontrado no PATH; pulando validação sintática automática de {label}")
        return
    tmp_dir = STAGED_DIR / "_syntax_check"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    checked = 0
    for rel_path, data in replacements.items():
        if not rel_path.endswith(".js"):
            continue
        tmp_f = tmp_dir / Path(rel_path).name
        tmp_f.write_bytes(data)
        res = subprocess.run(
            [node_exe, "--check", str(tmp_f)],
            capture_output=True,
            text=True,
            creationflags=CREATE_NO_WINDOW,
        )
        if res.returncode != 0:
            raise SyntaxError(f"Erro de sintaxe JS em {label}/{rel_path}:\n{res.stderr}")
        checked += 1
    shutil.rmtree(tmp_dir, ignore_errors=True)
    print(f"  [OK] Validação sintática Node.js passou em {checked} arquivos JS ({label})")


def is_admin() -> bool:
    try:
        import ctypes
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def stop_pcsuite_processes():
    print("\n--- Fechando processos e serviço de controle remoto do vivo Office Kit ---")
    subprocess.run(["sc", "stop", "vivo_remote_watch.exe"], capture_output=True, creationflags=CREATE_NO_WINDOW)
    time.sleep(1.0)
    procs = [
        "pcsuite.exe",
        "vivocontrol.exe",
        "vivo_remote_service.exe",
        "vivo_remote_watch.exe",
        "phoneCall.exe",
        "vivoScreen.exe",
        "PCMode.exe",
        "vCamera.exe",
        "ConnectStatus.exe",
    ]
    for proc in procs:
        subprocess.run(["taskkill", "/F", "/IM", proc], capture_output=True, creationflags=CREATE_NO_WINDOW)
    time.sleep(2.0)


def start_remote_service():
    subprocess.run(["sc", "start", "vivo_remote_watch.exe"], capture_output=True, creationflags=CREATE_NO_WINDOW)


def update_appdata_config(lang: str = "pt_BR"):
    cfg = get_lang_config(lang)
    loc = cfg["locale"]
    vlang = cfg["vlang"]
    win_id = cfg["win_lang_id"]
    print(f"\n--- Atualizando configuração de idioma do usuário (%APPDATA%\\pcsuite -> {loc}) ---")
    appdata_pcsuite = Path(os.environ["APPDATA"]) / "pcsuite"
    cfg_json = appdata_pcsuite / "config.json"
    if cfg_json.exists():
        data = json.loads(cfg_json.read_text(encoding="utf-8"))
        data["currentLanguage"] = loc
        data["vLang"] = vlang
        data["isRtl"] = False
        cfg_json.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  [OK] {cfg_json} -> currentLanguage={loc}, vLang={vlang}")

    cfg_ini = appdata_pcsuite / "config.ini"
    if cfg_ini.exists():
        ini_txt = cfg_ini.read_text(encoding="utf-8", errors="ignore")
        ini_txt = re.sub(r"(?m)^LanguageTag=.*$", f"LanguageTag={loc}", ini_txt)
        ini_txt = re.sub(r"(?m)^LanguageID=.*$", f"LanguageID={win_id}", ini_txt)
        cfg_ini.write_text(ini_txt, encoding="utf-8")
        print(f"  [OK] {cfg_ini} -> LanguageTag={loc}, LanguageID={win_id}")


def file_sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            chunk = f.read(4 * 1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def ensure_backups(install_dir: Path, is_already_patched: bool):
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "pcsuite_app.asar": install_dir / "resources" / "app.asar",
        "vivocontrol_app.asar": install_dir / "vivoControl" / "resources" / "app.asar",
        "phoneCall_zh-CN.ini": install_dir / "phoneCall" / "languages" / "zh-CN.ini",
        "vivoScreen.exe": install_dir / "vivoScreen" / "vivoScreen.exe",
        "PCMode.exe": install_dir / "vivoScreen" / "PCMode.exe",
        "vCamera_core.dll": install_dir / "vivoCamera" / "vCamera_core.dll",
        "appdata_config.json": Path(os.environ["APPDATA"]) / "pcsuite" / "config.json",
        "appdata_config.ini": Path(os.environ["APPDATA"]) / "pcsuite" / "config.ini",
    }
    print("\n--- Verificando backups originais ---")
    if not is_already_patched and (BACKUP_DIR / "pcsuite_app.asar").exists():
        # Installed version changed (e.g. app updated); archive previous backup first
        archive = BACKUP_DIR / f"prev_{int(time.time())}"
        archive.mkdir(parents=True, exist_ok=True)
        for bname in targets:
            old = BACKUP_DIR / bname
            if old.exists():
                shutil.move(str(old), str(archive / bname))
        print(f"  [NOVA VERSÃO DETECTADA] Backup anterior arquivado em: {archive}")

    for bname, src in targets.items():
        dst = BACKUP_DIR / bname
        if not src.exists():
            continue
        if dst.exists():
            print(f"  [PRESERVADO] Backup original já existe: {dst.name}")
        else:
            shutil.copy2(src, dst)
            print(f"  [BACKUP] Salvo: {dst}")


def run_restore(install_dir: Path, relaunch: bool = False, progress_cb=None):
    def _prog(pct: int, msg: str):
        if progress_cb:
            progress_cb(pct, msg)

    if not is_admin():
        raise PermissionError(
            "Permissão de Administrador necessária para restaurar arquivos na pasta de instalação."
        )
    if not (BACKUP_DIR / "pcsuite_app.asar").exists():
        raise FileNotFoundError(f"Nenhum backup original encontrado em:\n{BACKUP_DIR}")

    print("=== Restaurando backups originais ===")
    _prog(15, "Fechando vivo Office Kit...")
    stop_pcsuite_processes()

    targets = {
        "pcsuite_app.asar": install_dir / "resources" / "app.asar",
        "vivocontrol_app.asar": install_dir / "vivoControl" / "resources" / "app.asar",
        "phoneCall_zh-CN.ini": install_dir / "phoneCall" / "languages" / "zh-CN.ini",
        "vivoScreen.exe": install_dir / "vivoScreen" / "vivoScreen.exe",
        "PCMode.exe": install_dir / "vivoScreen" / "PCMode.exe",
        "vCamera_core.dll": install_dir / "vivoCamera" / "vCamera_core.dll",
        "appdata_config.json": Path(os.environ["APPDATA"]) / "pcsuite" / "config.json",
        "appdata_config.ini": Path(os.environ["APPDATA"]) / "pcsuite" / "config.ini",
    }
    _prog(40, "Restaurando arquivos originais...")
    total = len(targets)
    for idx, (bname, dst) in enumerate(targets.items(), 1):
        src = BACKUP_DIR / bname
        if src.exists():
            shutil.copy2(src, dst)
            print(f"  [RESTAURADO] {dst}")
        else:
            print(f"  [AVISO] Backup não encontrado: {src}")
        _prog(40 + int(45 * idx / total), f"Restaurando {bname}...")

    meta_file = BACKUP_DIR / "patch_meta.json"
    if meta_file.exists():
        try:
            meta_file.unlink()
        except OSError:
            pass

    _prog(90, "Reiniciando serviços...")
    start_remote_service()
    if relaunch and (install_dir / "pcsuite.exe").exists():
        subprocess.Popen(["explorer.exe", str(install_dir / "pcsuite.exe")])
    _prog(100, "Restauração concluída!")
    print("\nRestauração concluída!")


def restore_backups(install_dir: Path):
    run_restore(install_dir, relaunch=False)


def run_patch(install_dir: Path, dry_run: bool = False, relaunch: bool = False, progress_cb=None, lang: str = "pt_BR"):
    def _prog(pct: int, msg: str):
        if progress_cb:
            progress_cb(pct, msg)

    cfg = get_lang_config(lang)
    loc = cfg["locale"]
    qt_loc = cfg["qt_locale"]
    translations_file = cfg["translations_file"]
    is_en = (loc == "en_US")

    pcsuite_asar = install_dir / "resources" / "app.asar"
    vc_asar = install_dir / "vivoControl" / "resources" / "app.asar"
    phone_ini = install_dir / "phoneCall" / "languages" / "zh-CN.ini"

    for p in [pcsuite_asar, vc_asar, translations_file]:
        if not p.exists():
            raise FileNotFoundError(
                f"Required file not found: {p}" if is_en else f"Arquivo obrigatório não encontrado: {p}"
            )

    if not dry_run and not is_admin():
        raise PermissionError(
            f"Administrator privileges required to write to:\n{install_dir}"
            if is_en
            else f"Permissão de Administrador necessária para gravar em:\n{install_dir}"
        )

    _prog(5, f"Loading {cfg['short']} dictionaries..." if is_en else f"Carregando dicionários {cfg['short']}...")
    extra_translations = json.loads(translations_file.read_text(encoding="utf-8"))

    # Check if installed app.asar matches our last patched hash (idempotent) or already contains our marker
    meta_file = BACKUP_DIR / "patch_meta.json"
    meta = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.exists() else {}
    cur_pc_hash = file_sha256(pcsuite_asar)
    is_already_patched = (meta.get("patched_pcsuite_sha256") == cur_pc_hash)
    if not is_already_patched and (BACKUP_DIR / "pcsuite_app.asar").exists():
        try:
            _h, _b = read_asar_header(pcsuite_asar)
            _ren = read_asar_entry(pcsuite_asar, _h, _b, "dist/electron/renderer.js")
            if b"__vivoCurrentLang" in _ren:
                is_already_patched = True
        except Exception:
            pass

    src_pcsuite_asar = (BACKUP_DIR / "pcsuite_app.asar") if (is_already_patched and (BACKUP_DIR / "pcsuite_app.asar").exists()) else pcsuite_asar
    src_vc_asar = (BACKUP_DIR / "vivocontrol_app.asar") if (is_already_patched and (BACKUP_DIR / "vivocontrol_app.asar").exists()) else vc_asar

    _prog(15, f"Patching vivo Office Kit core ({cfg['short']})..." if is_en else f"Aplicando traduções ({cfg['short']}) no núcleo do vivo Office Kit...")
    pc_repl = patch_pcsuite_files(src_pcsuite_asar, extra_translations, lang=loc)
    validate_js_with_node(pc_repl, "pcsuite")

    _prog(35, f"Patching Remote Control (vivoControl -> {cfg['vlang']})..." if is_en else f"Aplicando traduções no Controle Remoto (vivoControl)...")
    vc_repl = patch_vivocontrol_files(src_vc_asar, lang=loc)
    validate_js_with_node(vc_repl, "vivoControl")

    STAGED_DIR.mkdir(parents=True, exist_ok=True)
    staged_pc = STAGED_DIR / "pcsuite_app.asar"
    staged_vc = STAGED_DIR / "vivocontrol_app.asar"
    staged_ini = STAGED_DIR / "phoneCall_zh-CN.ini"

    _prog(48, "Repacking pcsuite/app.asar (please wait)..." if is_en else "Reempacotando pcsuite/app.asar (aguarde)...")
    print("\n--- Reempacotando arquivos ASAR (staged) ---")
    rebuild_asar_surgical(src_pcsuite_asar, staged_pc, pc_repl)
    print(f"  [OK] Gerado: {staged_pc} ({staged_pc.stat().st_size / 1024 / 1024:.2f} MB)")

    _prog(62, "Repacking vivoControl/app.asar..." if is_en else "Reempacotando vivoControl/app.asar...")
    rebuild_asar_surgical(src_vc_asar, staged_vc, vc_repl)
    print(f"  [OK] Gerado: {staged_vc} ({staged_vc.stat().st_size / 1024 / 1024:.2f} MB)")

    staged_ini.write_text(extra_translations["phoneCall_zh-CN.ini"], encoding="utf-8")
    print(f"  [OK] Gerado: {staged_ini}")

    _prog(70, f"Patching Screen Mirroring, Desktop Mode & Camera ({qt_loc.decode()})..." if is_en else f"Traduzindo Espelhamento, Modo Desktop e Câmera ({qt_loc.decode()})...")
    print(f"\n--- Patching módulos Qt nativos (vivoScreen, PCMode, vCamera -> {qt_loc.decode()}.qm embutido) ---")
    qt_targets = [
        ("vivoScreen.exe", install_dir / "vivoScreen" / "vivoScreen.exe"),
        ("PCMode.exe", install_dir / "vivoScreen" / "PCMode.exe"),
        ("vCamera_core.dll", install_dir / "vivoCamera" / "vCamera_core.dll"),
    ]
    staged_qt = []
    for bname, inst_p in qt_targets:
        if not inst_p.exists():
            continue
        src_p = (BACKUP_DIR / bname) if (is_already_patched and (BACKUP_DIR / bname).exists()) else inst_p
        dst_p = STAGED_DIR / bname
        if patch_qt_binary_locale(src_p, dst_p, qt_loc):
            staged_qt.append((dst_p, inst_p))

    if dry_run:
        _prog(100, f"Dry-run ({cfg['short']}) completed!" if is_en else f"Dry-run ({cfg['short']}) concluído com sucesso!")
        print(f"\n[DRY-RUN ({loc}) CONCLUÍDO COM SUCESSO] Nenhum arquivo de instalação foi modificado.")
        return

    _prog(78, "Saving safe original backup..." if is_en else "Salvando backup original seguro...")
    ensure_backups(install_dir, is_already_patched)

    _prog(84, "Closing vivo Office Kit processes..." if is_en else "Fechando processos do vivo Office Kit...")
    stop_pcsuite_processes()

    _prog(90, "Installing translated files..." if is_en else "Instalando arquivos traduzidos...")
    print("\n--- Aplicando arquivos traduzidos ---")
    shutil.copy2(staged_pc, pcsuite_asar)
    print(f"  [APLICADO] {pcsuite_asar}")
    shutil.copy2(staged_vc, vc_asar)
    print(f"  [APLICADO] {vc_asar}")
    if phone_ini.exists():
        shutil.copy2(staged_ini, phone_ini)
        print(f"  [APLICADO] {phone_ini}")
    for dst_p, inst_p in staged_qt:
        shutil.copy2(dst_p, inst_p)
        print(f"  [APLICADO] {inst_p}")

    meta_file.write_text(
        json.dumps(
            {
                "patched_pcsuite_sha256": file_sha256(pcsuite_asar),
                "patched_vivocontrol_sha256": file_sha256(vc_asar),
                "patched_lang": loc,
                "patched_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "patcher_version": PATCHER_VERSION,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    _prog(95, f"Setting {cfg['short']} language & restarting services..." if is_en else f"Configurando idioma {cfg['short']} e reiniciando serviços...")
    update_appdata_config(lang=loc)
    start_remote_service()

    if relaunch and (install_dir / "pcsuite.exe").exists():
        print("\n--- Reiniciando vivo Office Kit ---")
        subprocess.Popen(["explorer.exe", str(install_dir / "pcsuite.exe")])
        print("  [OK] pcsuite.exe iniciado!")

    _prog(100, f"{cfg['name']} translation applied successfully!" if is_en else f"Tradução {cfg['short']} aplicada com sucesso!")
    print(f"\n=== TRADUÇÃO {cfg['short']} APLICADA COM SUCESSO! ===")


def main():
    detected_dir, detected_ver = detect_install_info()
    parser = argparse.ArgumentParser(description=f"Multi-language Patcher v{PATCHER_VERSION} (PT-BR / EN-US) for vivo Office Kit")
    parser.add_argument("--install-dir", type=Path, default=detected_dir)
    parser.add_argument("--lang", choices=SUPPORTED_LANGS, default="pt_BR", help="Target language: pt_BR or en_US")
    parser.add_argument("--dry-run", action="store_true", help="Gera e valida arquivos em staged sem alterar o programa")
    parser.add_argument("--apply", action="store_true", help="Faz backup, fecha o app e aplica o patch")
    parser.add_argument("--relaunch", action="store_true", help="Relança o vivo Office Kit após aplicar")
    parser.add_argument("--restore", action="store_true", help="Restaura o backup original")
    args = parser.parse_args()

    if not (args.dry_run or args.apply or args.restore):
        parser.print_help()
        sys.exit(1)

    if detected_ver:
        print(f"[INFO] vivo Office Kit detectado: v{detected_ver} em {args.install_dir}")

    try:
        if args.restore:
            run_restore(args.install_dir, relaunch=args.relaunch)
        else:
            run_patch(args.install_dir, dry_run=args.dry_run, relaunch=args.relaunch, lang=args.lang)
    except PermissionError as e:
        print(f"\n[ERRO] {e}")
        print("Execute o terminal como Administrador ou use a interface gráfica (gui_patcher.py / vivo-office-kit-ptbr.exe).")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERRO] {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
