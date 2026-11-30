#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
vivo Office Kit — Tradução Multilíngue (PT-BR + EN-US) / Multilingual (PT-BR + EN-US)
=====================================================================================

Interface gráfica moderna (tema escuro) BILÍNGUE para aplicar/restaurar a
tradução comunitária **Português do Brasil (PT-BR)** ou **English (US)** do
vivo Office Kit (vivo办公套件).

Bilingual (pt_BR / en_US) dark-themed GUI to apply/restore the community
translation of vivo Office Kit.

* Seletor de idioma integrado: TODA a interface traduz ao vivo.
  Integrated language selector: the whole UI translates live.
* Idioma inicial auto-detectado do sistema Windows
  (``locale.getlocale()`` / ``ctypes.GetUserDefaultUILanguage``);
  português -> ``pt_BR``, qualquer outro -> ``en_US``.
  Initial language auto-detected from Windows; Portuguese -> ``pt_BR``,
  anything else -> ``en_US``.

Feito SOMENTE com a biblioteca padrão do Python (tkinter + ttk).
ZERO dependências externas. Compatível com PyInstaller (--onefile --noconsole).
Pure Python standard library. Zero external dependencies.

A lógica de patch fica em ``patch_vivo_office_kit.py``; este módulo apenas
orquestra a UI, threading, progresso, log em tempo real e elevação UAC.
The patch logic lives in ``patch_vivo_office_kit.py``; this module only
orchestrates UI, threading, progress, live log and UAC elevation.
"""

from __future__ import annotations

import io
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from patch_vivo_office_kit import (
    BACKUP_DIR,
    LANG_CONFIGS,
    PATCHER_VERSION,
    SUPPORTED_LANGS,
    TESTED_APP_VERSION,
    detect_install_info,
    get_patch_status,
    is_admin,
    run_patch,
    run_restore,
)

# ---------------------------------------------------------------------------
# Constantes de UI
# ---------------------------------------------------------------------------

WINDOW_TITLE = "vivo Office Kit — Tradução PT-BR"
WINDOW_WIDTH = 720
WINDOW_HEIGHT = 640
MIN_WIDTH = 640
MIN_HEIGHT = 520

DEFAULT_LANG = "pt_BR"          # idioma padrão do patcher (suportado)
FALLBACK_LANG = "en_US"         # qualquer idioma do sistema que não seja PT -> EN
UI_LANGS = ("pt_BR", "en_US")   # idiomas da UI do próprio app

# Paleta escura inspirada no vivo Office Kit
C_BG = "#16161a"        # fundo da janela
C_CARD = "#212127"      # cartões
C_BORDER = "#32323d"    # bordas
C_ACCENT = "#415fff"    # destaque azul
C_SUCCESS = "#22c55e"   # verde sucesso
C_WARNING = "#f59e0b"   # amarelo aviso
C_ERROR = "#ef4444"     # vermelho erro
C_TEXT = "#f4f4f5"      # texto principal
C_MUTED = "#a1a1aa"     # texto secundário
C_RESTORE = "#2e2e38"   # botão "Restaurar Original" (cinza)
C_LOG_BG = "#111114"    # fundo da caixa de log

ACCENT_HOVER = "#5a72ff"
ACCENT_PRESSED = "#3349d9"
RESTORE_HOVER = "#3a3a46"
RESTORE_PRESSED = "#26262f"
GHOST_HOVER = "#2a2a33"

FONT_FAMILY = "Segoe UI"
FONT_LOG = "Consolas"
LOG_FONT_SIZE = 9

# Tokens que indicam "versão desconhecida" vindos do patcher (PT/EN)
UNKNOWN_VERSION_TOKENS = ("", "?", "desconhecida", "desconhecido", "unknown")

# Nomes próprios dos idiomas (não traduzem — são nomes nativos)
LANG_NAME_PT_BR = str((LANG_CONFIGS.get("pt_BR") or {}).get("name") or "Português (Brasil)")
LANG_NAME_EN_US = str((LANG_CONFIGS.get("en_US") or {}).get("name") or "English (US)")
# Garantia explícita dos rótulos exigidos
if LANG_NAME_PT_BR != "Português (Brasil)":
    LANG_NAME_PT_BR = "Português (Brasil)"
if LANG_NAME_EN_US != "English (US)":
    LANG_NAME_EN_US = "English (US)"

LANG_CARD_TITLE = "Idioma / Language"

# ---------------------------------------------------------------------------
# Tabela de traduções da UI (pt_BR + en_US)
# ---------------------------------------------------------------------------

STRINGS: dict[str, dict[str, str]] = {
    "pt_BR": {
        "window_title": "vivo Office Kit — Tradução PT-BR",
        "subtitle": "Patcher v{version} • vivo Office Kit v{app_version}+ • PT-BR / EN-US",
        "badge_checking": "Verificando...",
        "badge_not_installed": "Instalação não encontrada",
        "badge_ready": "Pronto para traduzir",
        "badge_translated": "Traduzido ({lang})",
        "lang_card_title": LANG_CARD_TITLE,
        "lang_pt_br": LANG_NAME_PT_BR,
        "lang_en_us": LANG_NAME_EN_US,
        "install_title": "Instalação",
        "browse": "Procurar...",
        "version_label": "Versão detectada: {version}  •  testado em v{tested}",
        "version_unknown": "Desconhecida",
        "version_warning": (
            "⚠ Aviso: versão detectada (v{version}) é diferente da versão "
            "testada (v{tested}). A tradução foi validada para v{tested}; "
            "provavelmente funciona, mas não é garantida. Faça backup antes."
        ),
        "relaunch_checkbox": "Abrir o vivo Office Kit automaticamente após concluir",
        "apply_btn": "Aplicar Tradução PT-BR",
        "restore_btn": "Restaurar Original",
        "open_backups_btn": "Abrir pasta de backups",
        "stage_ready": "Pronto.",
        "stage_starting": "Iniciando...",
        "stage_done": "Concluído!",
        "stage_error": "Ocorreu um erro.",
        "log_initial": (
            "vivo Office Kit — Tradução PT-BR (patcher v{version})\n"
            "Pronto. Clique em '{apply}' para começar.\n"
        ),
        "log_applying": "=== Aplicando tradução {lang} ===",
        "log_restoring": "=== Restaurando original ===",
        "log_install_dir": "Pasta de instalação: {path}",
        "log_relaunch": "Reabrir automaticamente após concluir: {value}",
        "log_yes": "sim",
        "log_no": "não",
        "log_error_prefix": "[ERRO]",
        "footer": (
            "Projeto independente, sem vínculo com a vivo Mobile Communication "
            "Co., Ltd. • Licença MIT"
        ),
        "dlg_error_title": "Erro",
        "dlg_no_folder_title": "Pasta não selecionada",
        "dlg_no_folder_msg": "Selecione a pasta de instalação do vivo Office Kit.",
        "dlg_admin_title": "Permissão de Administrador",
        "dlg_admin_msg": (
            "Esta operação precisa de privilégios de Administrador para "
            "gravar na pasta de instalação do vivo Office Kit.\n\n"
            "Uma solicitação de elevação (UAC) foi enviada ao Windows; "
            "clique em 'Sim' na janela do Windows.\n\n"
            "Se a janela não apareceu ou você cancelou, clique novamente "
            "e aceite a elevação — ou execute o app como Administrador."
        ),
        "dlg_browse_title": "Selecionar pasta de instalação do vivo Office Kit",
        "dlg_apply_ok_title": "Tradução aplicada",
        "dlg_apply_ok_msg": (
            "Tradução aplicada com sucesso!\n\n"
            "O vivo Office Kit será reaberto conforme a opção escolhida.\n"
            "Um backup dos arquivos originais foi salvo."
        ),
        "dlg_restore_ok_title": "Original restaurado",
        "dlg_restore_ok_msg": "Arquivos originais restaurados com sucesso!",
        "dlg_generic_error_msg": (
            "Ocorreu um erro:\n\n{error}\n\nConsulte a caixa de log para detalhes."
        ),
        "dlg_unknown_error": "Erro desconhecido.",
        "dlg_backup_error_msg": "Não foi possível abrir a pasta de backups:\n{error}",
    },
    "en_US": {
        "window_title": "vivo Office Kit — English (US) Translation",
        "subtitle": "Patcher v{version} • vivo Office Kit v{app_version}+ • PT-BR / EN-US",
        "badge_checking": "Checking...",
        "badge_not_installed": "Installation not found",
        "badge_ready": "Ready to translate",
        "badge_translated": "Translated ({lang})",
        "lang_card_title": LANG_CARD_TITLE,
        "lang_pt_br": LANG_NAME_PT_BR,
        "lang_en_us": LANG_NAME_EN_US,
        "install_title": "Installation",
        "browse": "Browse...",
        "version_label": "Detected version: {version}  •  tested on v{tested}",
        "version_unknown": "Unknown",
        "version_warning": (
            "⚠ Warning: detected version (v{version}) differs from the tested "
            "version (v{tested}). The translation was validated for v{tested}; "
            "it will probably work, but it is not guaranteed. Make a backup first."
        ),
        "relaunch_checkbox": "Open vivo Office Kit automatically after finishing",
        "apply_btn": "Apply English (US) Translation",
        "restore_btn": "Restore Original",
        "open_backups_btn": "Open backup folder",
        "stage_ready": "Ready.",
        "stage_starting": "Starting...",
        "stage_done": "Done!",
        "stage_error": "An error occurred.",
        "log_initial": (
            "vivo Office Kit — English (US) Translation (patcher v{version})\n"
            "Ready. Click '{apply}' to start.\n"
        ),
        "log_applying": "=== Applying {lang} translation ===",
        "log_restoring": "=== Restoring original ===",
        "log_install_dir": "Installation folder: {path}",
        "log_relaunch": "Reopen automatically after finishing: {value}",
        "log_yes": "yes",
        "log_no": "no",
        "log_error_prefix": "[ERROR]",
        "footer": (
            "Independent project, not affiliated with vivo Mobile "
            "Communication Co., Ltd. • MIT License"
        ),
        "dlg_error_title": "Error",
        "dlg_no_folder_title": "No folder selected",
        "dlg_no_folder_msg": "Select the vivo Office Kit installation folder.",
        "dlg_admin_title": "Administrator permission",
        "dlg_admin_msg": (
            "This operation requires Administrator privileges to write to "
            "the vivo Office Kit installation folder.\n\n"
            "An elevation request (UAC) has been sent to Windows; "
            "click 'Yes' in the Windows dialog.\n\n"
            "If no dialog appeared or you cancelled, click again "
            "and accept the elevation — or run the app as Administrator."
        ),
        "dlg_browse_title": "Select vivo Office Kit installation folder",
        "dlg_apply_ok_title": "Translation applied",
        "dlg_apply_ok_msg": (
            "Translation applied successfully!\n\n"
            "vivo Office Kit will reopen according to your choice.\n"
            "A backup of the original files was saved."
        ),
        "dlg_restore_ok_title": "Original restored",
        "dlg_restore_ok_msg": "Original files restored successfully!",
        "dlg_generic_error_msg": (
            "An error occurred:\n\n{error}\n\nCheck the log box for details."
        ),
        "dlg_unknown_error": "Unknown error.",
        "dlg_backup_error_msg": "Could not open the backup folder:\n{error}",
    },
}


def _is_portuguese(code: str | None) -> bool:
    """True se o código de idioma indica Português (pt, pt_BR, pt-PT, Portuguese*, ...)."""
    if not code:
        return False
    norm = str(code).strip().lower().replace("-", "_").replace(".", "_").replace("@", "_")
    return (
        norm.startswith("pt")
        or norm.startswith("portuguese")
        or norm.startswith("português")
        or norm.startswith("portugues")
        or norm in ("ptbr", "pt_br")
    )


def detect_system_language() -> str:
    """Auto-detecta o idioma inicial do sistema Windows.

    Ordem: ``locale.getlocale()`` -> ``ctypes.GetUserDefaultUILanguage`` ->
    variáveis de ambiente. Se for português -> ``pt_BR``; caso contrário
    -> ``en_US``.
    """
    # 1) locale.getlocale()
    try:
        import locale

        try:
            loc = locale.getlocale()
        except Exception:
            loc = (None, None)
        if loc and loc[0]:
            return "pt_BR" if _is_portuguese(loc[0]) else FALLBACK_LANG
    except Exception:
        pass

    # 2) Windows UI language id via ctypes
    try:
        import ctypes

        windll = getattr(ctypes, "windll", None)
        if windll is not None:
            try:
                langid = int(windll.kernel32.GetUserDefaultUILanguage())
                primary = langid & 0x3FF  # PRIMARYLANGID
                LANG_PORTUGUESE = 0x16
                if primary == LANG_PORTUGUESE or langid in (0x416, 1046, 0x816, 2070):
                    return "pt_BR"
                return FALLBACK_LANG
            except Exception:
                pass
    except Exception:
        pass

    # 3) Variáveis de ambiente
    for var in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
        value = os.environ.get(var)
        if value:
            first = value.split(":")[0].split(";")[0].split(",")[0]
            return "pt_BR" if _is_portuguese(first) else FALLBACK_LANG

    # 4) Padrão
    return FALLBACK_LANG


def lang_short(code: str | None) -> str:
    """Sigla curta do idioma instalado (PT-BR / EN-US) usando LANG_CONFIGS."""
    cfg = LANG_CONFIGS.get(code or "") or {}
    short = str(cfg.get("short") or "")
    if short:
        return short
    if code:
        return str(code).replace("_", "-").upper()
    return ""


def tr(ui_lang: str, key: str, **fmt) -> str:
    """Traduz `key` para `ui_lang`, com formatação opcional; fallback pt_BR."""
    table = STRINGS.get(ui_lang) or STRINGS.get(DEFAULT_LANG) or {}
    template = table.get(key)
    if template is None:
        template = (STRINGS.get(DEFAULT_LANG) or {}).get(key, key)
    if fmt:
        try:
            return template.format(**fmt)
        except (KeyError, IndexError, ValueError):
            return template
    return template


# ---------------------------------------------------------------------------
# DPI awareness (Windows)
# ---------------------------------------------------------------------------


def enable_dpi_awareness() -> None:
    """Ativa DPI awareness no Windows via ctypes.SetProcessDpiAwareness(1).

    Seguro em qualquer plataforma; qualquer falha é ignorada (try/except).
    Deve ser chamado ANTES de criar a janela Tk.
    """
    if os.name != "nt":
        return
    try:
        import ctypes

        try:
            # Windows 8.1+ (shcore.dll): PROCESS_SYSTEM_DPI_AWARE = 1
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
            return
        except Exception:
            pass
        try:
            ctypes.windll.shell32.SetProcessDpiAwareness(1)
            return
        except Exception:
            pass
        try:
            # Windows Vista+ fallback
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Elevação UAC (Windows)
# ---------------------------------------------------------------------------


def request_uac_elevation(argv: list[str] | None = None) -> bool:
    """Solicita elevação UAC reabrindo o app como Administrador.

    Usa ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable,
    params, None, 1). Suporta tanto script ``.py`` quanto executável
    PyInstaller (``sys.frozen``).

    Retorna True se o Windows aceitou iniciar a instância elevada
    (código de retorno > 32); False caso contrário (ex.: usuário cancelou).
    """
    if os.name != "nt":
        return False

    import ctypes

    args = list(sys.argv[1:] if argv is None else argv)

    if getattr(sys, "frozen", False):
        # PyInstaller: sys.executable já é o .exe do app; não repetir script.
        executable = sys.executable
        params = subprocess.list2cmdline(args)
    else:
        # Script Python: python.exe + caminho do gui_patcher.py + args.
        executable = sys.executable
        script_path = os.path.abspath(sys.argv[0])
        params = subprocess.list2cmdline([script_path] + args)

    try:
        rc = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", executable, params, None, 1
        )
        try:
            return int(rc) > 32
        except (TypeError, ValueError):
            return bool(rc)
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Redirecionamento de stdout -> queue (thread-safe)
# ---------------------------------------------------------------------------


class QueueWriter(io.TextIOBase):
    """Escreve em uma queue.Queue para a UI consumir via root.after."""

    def __init__(self, q: "queue.Queue[tuple]", passthrough=None):
        super().__init__()
        self._queue = q
        self._passthrough = passthrough

    def writable(self) -> bool:  # pragma: no cover - trivial
        return True

    def write(self, s) -> int:  # type: ignore[override]
        if s is None:
            return 0
        if not isinstance(s, str):
            s = str(s)
        if s:
            try:
                self._queue.put(("log", s))
            except Exception:
                pass
            if self._passthrough is not None:
                try:
                    self._passthrough.write(s)
                except Exception:
                    pass
        return len(s)

    def flush(self) -> None:  # pragma: no cover - trivial
        if self._passthrough is not None:
            try:
                self._passthrough.flush()
            except Exception:
                pass


# ---------------------------------------------------------------------------
# Aplicação
# ---------------------------------------------------------------------------


class VivoOfficeKitApp(tk.Tk):
    """Janela principal da interface bilíngue (pt_BR / en_US)."""

    def __init__(self) -> None:
        super().__init__()

        self.configure(bg=C_BG)
        self.minsize(MIN_WIDTH, MIN_HEIGHT)

        # Estado
        self._event_queue: "queue.Queue[tuple]" = queue.Queue()
        self._running = False
        self._last_action = "apply"
        self.detected_version = ""
        self._ready = False
        self._applying_lang = False

        self.install_dir = tk.StringVar(master=self, value="")
        self.relaunch_after = tk.BooleanVar(master=self, value=True)

        # Seletor de idioma: controla TANTO a UI quanto o idioma do patch.
        # Requisito: run_patch(..., lang=self.selected_lang.get())
        initial_lang = detect_system_language()
        if initial_lang not in SUPPORTED_LANGS:
            initial_lang = DEFAULT_LANG
        self.selected_lang = tk.StringVar(master=self, value=initial_lang)
        self.selected_lang.trace_add("write", self._on_selected_lang_changed)

        self._build_styles()
        self._build_layout()
        self._detect_installation()

        self._ready = True
        self.apply_language()  # aplica textos no idioma detectado

        # Mensagem inicial do log no idioma atual
        self._append_log(
            self.t(
                "log_initial",
                version=PATCHER_VERSION,
                apply=self.t("apply_btn"),
            )
        )

        self.title(self.t("window_title"))
        self._center_window(WINDOW_WIDTH, WINDOW_HEIGHT)

        # Loop de drenagem da queue (thread-safety no Tkinter)
        self.after(40, self._drain_queue)

    # ------------------------------------------------------------------
    # i18n
    # ------------------------------------------------------------------

    def current_lang(self) -> str:
        try:
            lang = self.selected_lang.get()
        except Exception:
            lang = DEFAULT_LANG
        if lang not in STRINGS:
            lang = DEFAULT_LANG
        return lang

    def t(self, key: str, **fmt) -> str:
        """Traduz `key` para o idioma selecionado."""
        return tr(self.current_lang(), key, **fmt)

    def _on_selected_lang_changed(self, *_args) -> None:
        """Callback do trace do tk.StringVar `selected_lang`."""
        if not self._ready or self._applying_lang:
            return
        self.apply_language()

    def set_language(self, code: str) -> None:
        """Seleciona idioma (pt_BR / en_US); a UI traduz ao vivo."""
        code = str(code)
        if code not in SUPPORTED_LANGS:
            return
        if self.selected_lang.get() != code:
            self.selected_lang.set(code)  # dispara _on_selected_lang_changed
        else:
            self.apply_language()

    def apply_language(self, *_args) -> None:
        """(Re)aplica TODOS os textos da interface no idioma selecionado."""
        if self._applying_lang:
            return
        self._applying_lang = True
        try:
            s_title = self.t("window_title")

            # Título da janela + header
            try:
                self.title(s_title)
            except Exception:
                pass
            if hasattr(self, "title_label"):
                self.title_label.configure(text=s_title)
            if hasattr(self, "subtitle_label"):
                self.subtitle_label.configure(
                    text=self.t(
                        "subtitle",
                        version=PATCHER_VERSION,
                        app_version=TESTED_APP_VERSION,
                    )
                )

            # Card de idioma
            if hasattr(self, "lang_card_title"):
                self.lang_card_title.configure(text=self.t("lang_card_title"))
            self._refresh_lang_buttons()

            # Card de instalação
            if hasattr(self, "install_title"):
                self.install_title.configure(text=self.t("install_title"))
            if hasattr(self, "browse_btn"):
                self.browse_btn.configure(text=self.t("browse"))

            # Checkbox
            if hasattr(self, "relaunch_check"):
                self.relaunch_check.configure(text=self.t("relaunch_checkbox"))

            # Botões
            if hasattr(self, "apply_btn"):
                self.apply_btn.configure(text=self.t("apply_btn"))
            if hasattr(self, "restore_btn"):
                self.restore_btn.configure(text=self.t("restore_btn"))
            if hasattr(self, "backup_btn"):
                self.backup_btn.configure(text=self.t("open_backups_btn"))

            # Rodapé
            if hasattr(self, "footer_label"):
                self.footer_label.configure(text=self.t("footer"))

            # Stage inicial / idle
            if not self._running and hasattr(self, "stage_var"):
                current = self.stage_var.get()
                known = {tr(l, "stage_ready") for l in STRINGS} | {tr(l, "stage_done") for l in STRINGS} | {tr(l, "stage_error") for l in STRINGS} | {""}
                if current in known:
                    self.stage_var.set(self.t("stage_ready"))

            # Recalcula versão + aviso + badge no idioma atual
            self.refresh_status()
        finally:
            self._applying_lang = False

    def _refresh_lang_buttons(self) -> None:
        """Estiliza os botões do segmented control conforme seleção."""
        selected = self.current_lang()
        if not hasattr(self, "lang_pt_btn"):
            return
        try:
            self.lang_pt_btn.configure(
                text=self.t("lang_pt_br"),
                bg=(C_ACCENT if selected == "pt_BR" else C_CARD),
                fg=("#ffffff" if selected == "pt_BR" else C_MUTED),
                activebackground=(ACCENT_HOVER if selected == "pt_BR" else C_BORDER),
                activeforeground="#ffffff",
            )
            self.lang_en_btn.configure(
                text=self.t("lang_en_us"),
                bg=(C_ACCENT if selected == "en_US" else C_CARD),
                fg=("#ffffff" if selected == "en_US" else C_MUTED),
                activebackground=(ACCENT_HOVER if selected == "en_US" else C_BORDER),
                activeforeground="#ffffff",
            )
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Estilos (tema escuro, ttk, stdlib)
    # ------------------------------------------------------------------

    def _build_styles(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        base_font = (FONT_FAMILY, 10)

        style.configure(
            ".",
            background=C_BG,
            foreground=C_TEXT,
            fieldbackground=C_CARD,
            bordercolor=C_BORDER,
            lightcolor=C_BORDER,
            darkcolor=C_BORDER,
            troughcolor=C_CARD,
            selectbackground=C_ACCENT,
            selectforeground="#ffffff",
            insertcolor=C_TEXT,
            font=base_font,
        )

        style.configure("TFrame", background=C_BG)
        style.configure("Card.TFrame", background=C_CARD)
        style.configure("Buttons.TFrame", background=C_BG)

        style.configure("TLabel", background=C_BG, foreground=C_TEXT)
        style.configure("Muted.TLabel", background=C_BG, foreground=C_MUTED)
        style.configure("Title.TLabel", background=C_BG, foreground=C_TEXT,
                        font=(FONT_FAMILY, 15, "bold"))
        style.configure("Subtitle.TLabel", background=C_BG, foreground=C_MUTED,
                        font=(FONT_FAMILY, 10))
        style.configure("Version.TLabel", background=C_BG, foreground=C_MUTED,
                        font=(FONT_FAMILY, 9))
        style.configure("Card.TLabel", background=C_CARD, foreground=C_TEXT)
        style.configure("CardTitle.TLabel", background=C_CARD, foreground=C_TEXT,
                        font=(FONT_FAMILY, 11, "bold"))
        style.configure("CardMuted.TLabel", background=C_CARD, foreground=C_MUTED,
                        font=(FONT_FAMILY, 9))
        style.configure("Path.TLabel", background=C_CARD, foreground=C_MUTED,
                        font=(FONT_FAMILY, 9))
        style.configure("Warning.TLabel", background=C_CARD, foreground=C_WARNING,
                        font=(FONT_FAMILY, 9))
        style.configure("Stage.TLabel", background=C_BG, foreground=C_MUTED,
                        font=(FONT_FAMILY, 9))
        style.configure("Footer.TLabel", background=C_BG, foreground=C_MUTED,
                        font=(FONT_FAMILY, 8))

        # Botões
        style.configure(
            "TButton",
            background=C_CARD,
            foreground=C_TEXT,
            bordercolor=C_BORDER,
            lightcolor=C_BORDER,
            darkcolor=C_BORDER,
            padding=(12, 8),
            relief="flat",
            font=(FONT_FAMILY, 10),
        )
        style.map(
            "TButton",
            background=[("active", C_BORDER), ("pressed", C_BORDER),
                        ("disabled", C_CARD)],
            foreground=[("disabled", C_MUTED)],
            bordercolor=[("active", C_BORDER)],
        )

        style.configure(
            "Accent.TButton",
            background=C_ACCENT,
            foreground="#ffffff",
            bordercolor=C_ACCENT,
            lightcolor=C_ACCENT,
            darkcolor=C_ACCENT,
            padding=(16, 10),
            relief="flat",
            font=(FONT_FAMILY, 10, "bold"),
        )
        style.map(
            "Accent.TButton",
            background=[("active", ACCENT_HOVER), ("pressed", ACCENT_PRESSED),
                        ("disabled", "#2b2b45")],
            foreground=[("disabled", C_MUTED)],
            bordercolor=[("active", ACCENT_HOVER), ("disabled", "#2b2b45")],
        )

        style.configure(
            "Restore.TButton",
            background=C_RESTORE,
            foreground=C_TEXT,
            bordercolor=C_RESTORE,
            lightcolor=C_RESTORE,
            darkcolor=C_RESTORE,
            padding=(16, 10),
            relief="flat",
            font=(FONT_FAMILY, 10),
        )
        style.map(
            "Restore.TButton",
            background=[("active", RESTORE_HOVER), ("pressed", RESTORE_PRESSED),
                        ("disabled", "#24242b")],
            foreground=[("disabled", C_MUTED)],
            bordercolor=[("active", RESTORE_HOVER), ("disabled", "#24242b")],
        )

        style.configure(
            "Ghost.TButton",
            background=C_CARD,
            foreground=C_MUTED,
            bordercolor=C_BORDER,
            padding=(10, 4),
            relief="flat",
            font=(FONT_FAMILY, 9),
        )
        style.map(
            "Ghost.TButton",
            background=[("active", GHOST_HOVER), ("disabled", C_CARD)],
            foreground=[("active", C_TEXT), ("disabled", C_MUTED)],
        )

        # Checkbutton
        try:
            style.configure(
                "TCheckbutton",
                background=C_BG,
                foreground=C_TEXT,
                indicatorcolor=C_CARD,
                indicatormargin=4,
                padding=4,
                font=base_font,
            )
            style.map(
                "TCheckbutton",
                background=[("active", C_BG)],
                indicatorcolor=[("selected", C_ACCENT), ("active", C_BORDER)],
                foreground=[("disabled", C_MUTED)],
            )
        except tk.TclError:
            pass

        # Progressbar
        style.configure(
            "TProgressbar",
            troughcolor=C_CARD,
            background=C_ACCENT,
            bordercolor=C_BORDER,
            lightcolor=C_ACCENT,
            darkcolor=C_ACCENT,
            thickness=10,
        )

        # Scrollbar discreta
        style.configure(
            "Vertical.TScrollbar",
            background=C_CARD,
            troughcolor=C_BG,
            bordercolor=C_BG,
            arrowcolor=C_MUTED,
        )

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build_layout(self) -> None:
        outer = ttk.Frame(self, style="TFrame", padding=(18, 14, 18, 12))
        outer.pack(fill="both", expand=True)

        self._build_header(outer)
        self._build_language_card(outer)   # card "Idioma / Language"
        self._build_install_card(outer)
        self._build_options(outer)
        self._build_buttons(outer)
        self._build_progress(outer)
        self._build_log(outer)

        self.footer_label = ttk.Label(outer, text="", style="Footer.TLabel")
        self.footer_label.pack(fill="x", pady=(8, 0))

    def _build_header(self, parent: ttk.Frame) -> None:
        header = ttk.Frame(parent, style="TFrame")
        header.pack(fill="x", pady=(0, 12))

        left = ttk.Frame(header, style="TFrame")
        left.pack(side="left", fill="x", expand=True)

        self.title_label = ttk.Label(left, text="", style="Title.TLabel")
        self.title_label.pack(anchor="w")
        self.subtitle_label = ttk.Label(left, text="", style="Subtitle.TLabel")
        self.subtitle_label.pack(anchor="w", pady=(2, 0))

        # Badge de status colorido
        self.badge = tk.Label(
            header,
            text=self.t("badge_checking"),
            bg=C_ACCENT,
            fg="#ffffff",
            font=(FONT_FAMILY, 9, "bold"),
            padx=10,
            pady=4,
        )
        self.badge.pack(side="right", anchor="n")

    def _build_language_card(self, parent: ttk.Frame) -> None:
        """Card elegante 'Idioma / Language' logo abaixo do header."""
        card = tk.Frame(
            parent, bg=C_CARD, highlightbackground=C_BORDER,
            highlightthickness=1, bd=0,
        )
        card.pack(fill="x", pady=(0, 10))

        inner = tk.Frame(card, bg=C_CARD)
        inner.pack(fill="x", padx=14, pady=10)

        self.lang_card_title = tk.Label(
            inner, text=LANG_CARD_TITLE, bg=C_CARD, fg=C_TEXT,
            font=(FONT_FAMILY, 11, "bold"),
        )
        self.lang_card_title.pack(anchor="w")

        # Segmented control (pills) com fundo-borda
        seg = tk.Frame(inner, bg=C_BORDER, padx=2, pady=2)
        seg.pack(anchor="w", pady=(8, 0))

        pill_font = (FONT_FAMILY, 9, "bold")
        self.lang_pt_btn = tk.Button(
            seg,
            text=LANG_NAME_PT_BR,
            command=lambda: self.set_language("pt_BR"),
            relief="flat", bd=0, padx=16, pady=6,
            font=pill_font, cursor="hand2",
            bg=C_CARD, fg=C_MUTED,
            activebackground=C_BORDER, activeforeground="#ffffff",
            highlightthickness=0,
        )
        self.lang_pt_btn.pack(side="left")

        self.lang_en_btn = tk.Button(
            seg,
            text=LANG_NAME_EN_US,
            command=lambda: self.set_language("en_US"),
            relief="flat", bd=0, padx=16, pady=6,
            font=pill_font, cursor="hand2",
            bg=C_CARD, fg=C_MUTED,
            activebackground=C_BORDER, activeforeground="#ffffff",
            highlightthickness=0,
        )
        self.lang_en_btn.pack(side="left")

    def _build_install_card(self, parent: ttk.Frame) -> None:
        card = tk.Frame(
            parent, bg=C_CARD, highlightbackground=C_BORDER,
            highlightthickness=1, bd=0,
        )
        card.pack(fill="x", pady=(0, 10))

        inner = tk.Frame(card, bg=C_CARD)
        inner.pack(fill="x", padx=14, pady=12)

        self.install_title = ttk.Label(inner, text="", style="CardTitle.TLabel")
        self.install_title.pack(anchor="w")

        # Caminho detectado automaticamente / selecionado manualmente
        path_row = tk.Frame(inner, bg=C_CARD)
        path_row.pack(fill="x", pady=(8, 0))

        path_entry = ttk.Entry(path_row, textvariable=self.install_dir)
        path_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.path_entry = path_entry
        # Confirmar edição manual atualiza o status
        path_entry.bind("<Return>", lambda _e: self.refresh_status())
        path_entry.bind("<FocusOut>", lambda _e: self.refresh_status())

        self.browse_btn = ttk.Button(
            path_row, text="", style="Ghost.TButton",
            command=self.on_browse,
        )
        self.browse_btn.pack(side="right")

        # Versão detectada + aviso amigável
        self.version_var = tk.StringVar(master=self, value="")
        ttk.Label(inner, textvariable=self.version_var, style="CardMuted.TLabel").pack(
            anchor="w", pady=(6, 0)
        )

        self.version_warning_var = tk.StringVar(master=self, value="")
        self.version_warning_label = ttk.Label(
            inner, textvariable=self.version_warning_var, style="Warning.TLabel",
            wraplength=560, justify="left",
        )
        self.version_warning_label.pack(anchor="w", pady=(2, 0))

    def _build_options(self, parent: ttk.Frame) -> None:
        self.relaunch_check = ttk.Checkbutton(
            parent,
            text="",
            variable=self.relaunch_after,
            style="TCheckbutton",
        )
        self.relaunch_check.pack(anchor="w", pady=(2, 10))

    def _build_buttons(self, parent: ttk.Frame) -> None:
        buttons = ttk.Frame(parent, style="Buttons.TFrame")
        buttons.pack(fill="x", pady=(0, 10))
        buttons.columnconfigure(0, weight=1)
        buttons.columnconfigure(1, weight=1)

        self.apply_btn = ttk.Button(
            buttons, text="", style="Accent.TButton",
            command=lambda: self.start_action("apply"),
        )
        self.apply_btn.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.restore_btn = ttk.Button(
            buttons, text="", style="Restore.TButton",
            command=lambda: self.start_action("restore"), state="disabled",
        )
        self.restore_btn.grid(row=0, column=1, sticky="ew", padx=(8, 0))

        # Botão discreto para abrir a pasta de backups (quando existir)
        self.backup_btn = ttk.Button(
            buttons, text="", style="Ghost.TButton",
            command=self.on_open_backups,
        )
        self.backup_btn.grid(row=1, column=0, columnspan=2, sticky="w", pady=(8, 0))
        self.backup_btn.grid_remove()

    def _build_progress(self, parent: ttk.Frame) -> None:
        self.progress = ttk.Progressbar(
            parent, mode="determinate", maximum=100, value=0,
            style="TProgressbar",
        )
        self.progress.pack(fill="x", pady=(2, 4))

        self.stage_var = tk.StringVar(master=self, value="")
        ttk.Label(parent, textvariable=self.stage_var, style="Stage.TLabel").pack(
            anchor="w", pady=(0, 8)
        )

    def _build_log(self, parent: ttk.Frame) -> None:
        log_frame = tk.Frame(
            parent, bg=C_LOG_BG, highlightbackground=C_BORDER,
            highlightthickness=1, bd=0,
        )
        log_frame.pack(fill="both", expand=True)

        self.log_text = tk.Text(
            log_frame,
            bg=C_LOG_BG,
            fg=C_TEXT,
            insertbackground=C_TEXT,
            selectbackground=C_ACCENT,
            selectforeground="#ffffff",
            font=(FONT_LOG, LOG_FONT_SIZE),
            wrap="word",
            state="disabled",
            relief="flat",
            bd=0,
            padx=8,
            pady=8,
            height=10,
        )
        self.log_text.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(
            log_frame, orient="vertical", command=self.log_text.yview,
        )
        scrollbar.pack(side="right", fill="y")
        self.log_text.configure(yscrollcommand=scrollbar.set)

    # ------------------------------------------------------------------
    # Posicionamento
    # ------------------------------------------------------------------

    def _center_window(self, width: int, height: int) -> None:
        self.update_idletasks()
        try:
            screen_w = self.winfo_screenwidth()
            screen_h = self.winfo_screenheight()
        except tk.TclError:
            screen_w, screen_h = width, height
        x = max((screen_w - width) // 2, 0)
        y = max((screen_h - height) // 2, 0)
        self.geometry(f"{width}x{height}+{x}+{y}")

    # ------------------------------------------------------------------
    # Detecção de instalação / status
    # ------------------------------------------------------------------

    def _detect_installation(self) -> None:
        detected_dir = ""
        detected_ver = ""
        try:
            detected_dir_obj, detected_ver_obj = detect_install_info()
            detected_dir = str(detected_dir_obj or "")
            detected_ver = str(detected_ver_obj or "")
        except Exception:
            pass

        self.detected_version = detected_ver

        if not self.install_dir.get().strip():
            self.install_dir.set(detected_dir)

        self.refresh_status()

    def refresh_status(self) -> None:
        raw = self.install_dir.get().strip()
        install_dir = Path(raw) if raw else Path(".")

        status: dict = {}
        try:
            status = get_patch_status(install_dir) or {}
        except Exception:
            status = {}

        installed = bool(status.get("installed"))
        is_patched = bool(status.get("is_patched"))
        backup_exists = bool(status.get("backup_exists"))

        # Versão detectada do vivo Office Kit + aviso se diferente da testada
        app_version_raw = str(status.get("app_version") or "").strip()
        app_version_known = app_version_raw.lower() not in UNKNOWN_VERSION_TOKENS
        if not app_version_known:
            app_version = self.detected_version or app_version_raw
        else:
            app_version = app_version_raw
        app_version = (app_version or "").strip()
        app_version_known = app_version.lower() not in UNKNOWN_VERSION_TOKENS
        if not app_version or not app_version_known:
            app_version_display = self.t("version_unknown")
            app_version_known = False
        else:
            app_version_display = app_version

        self.version_var.set(
            self.t(
                "version_label",
                version=app_version_display,
                tested=TESTED_APP_VERSION,
            )
        )

        if app_version_known and app_version != TESTED_APP_VERSION:
            self.version_warning_var.set(
                self.t(
                    "version_warning",
                    version=app_version,
                    tested=TESTED_APP_VERSION,
                )
            )
        else:
            self.version_warning_var.set("")

        # Badge de status (usa status.get("patched_lang"))
        if not installed:
            badge_text, badge_color = self.t("badge_not_installed"), C_ERROR
        elif is_patched:
            patched_lang = str(status.get("patched_lang") or "").strip()
            short = lang_short(patched_lang)
            badge_text = self.t("badge_translated", lang=short) if short else self.t("badge_translated", lang="?")
            badge_color = C_SUCCESS
        else:
            badge_text, badge_color = self.t("badge_ready"), C_ACCENT
        try:
            self.badge.configure(text=badge_text, bg=badge_color)
        except Exception:
            pass

        # Estados dos botões
        if not self._running:
            self.apply_btn.configure(
                state=("normal" if installed else "disabled")
            )
            self.restore_btn.configure(
                state=("normal" if (installed and backup_exists) else "disabled")
            )

        # Botão discreto "Abrir pasta de backups" quando a pasta existir
        backup_dir_exists = False
        try:
            backup_dir_exists = Path(str(BACKUP_DIR)).is_dir()
        except Exception:
            backup_dir_exists = False

        if (backup_exists or backup_dir_exists) and not self._running:
            self.backup_btn.grid()
        else:
            self.backup_btn.grid_remove()

    # ------------------------------------------------------------------
    # Callbacks
    # ------------------------------------------------------------------

    def on_browse(self) -> None:
        initial = self.install_dir.get().strip() or None
        try:
            chosen = filedialog.askdirectory(
                parent=self,
                title=self.t("dlg_browse_title"),
                initialdir=initial,
            )
        except Exception:
            chosen = ""
        if chosen:
            self.install_dir.set(chosen)
            self.refresh_status()

    def on_open_backups(self) -> None:
        try:
            path = str(BACKUP_DIR)
            if os.name == "nt" and hasattr(os, "startfile"):
                os.startfile(path)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception as e:
            messagebox.showerror(
                self.t("dlg_error_title"),
                self.t("dlg_backup_error_msg", error=e),
                parent=self,
            )

    def start_action(self, action: str) -> None:
        if self._running:
            return

        raw = self.install_dir.get().strip()
        if not raw:
            messagebox.showwarning(
                self.t("dlg_no_folder_title"),
                self.t("dlg_no_folder_msg"),
                parent=self,
            )
            return

        install_dir = Path(raw)

        # Elevação UAC: exige administrador para gravar na pasta de instalação
        try:
            admin = bool(is_admin())
        except Exception:
            admin = False

        if not admin:
            self._handle_elevation()
            return

        relaunch = bool(self.relaunch_after.get())
        # Requisito: passar lang=self.selected_lang.get() para run_patch(...)
        lang = self.selected_lang.get()
        if lang not in SUPPORTED_LANGS:
            lang = DEFAULT_LANG

        self._running = True
        self._last_action = action
        self._set_buttons_running(True)
        self._clear_log()
        self._set_progress(0, self.t("stage_starting"))

        if action == "apply":
            short = lang_short(lang)
            self._append_log("\n" + self.t("log_applying", lang=short) + "\n")
        else:
            self._append_log("\n" + self.t("log_restoring") + "\n")
        self._append_log(self.t("log_install_dir", path=install_dir) + "\n")
        self._append_log(
            self.t(
                "log_relaunch",
                value=self.t("log_yes") if relaunch else self.t("log_no"),
            )
            + "\n\n"
        )

        worker = threading.Thread(
            target=self._worker,
            args=(action, install_dir, relaunch, lang),
            daemon=True,
            name=f"vivo-worker-{action}",
        )
        worker.start()

    def _handle_elevation(self) -> None:
        args = ["--lang", self.current_lang()]
        ok = request_uac_elevation(args)
        if ok:
            # Fechar instância não-elevada; a nova instância roda como admin.
            try:
                self.destroy()
            except Exception:
                pass
            sys.exit(0)
        else:
            messagebox.showerror(
                self.t("dlg_admin_title"),
                self.t("dlg_admin_msg"),
                parent=self,
            )

    # ------------------------------------------------------------------
    # Worker thread (stdout capturado em tempo real)
    # ------------------------------------------------------------------

    def _worker(self, action: str, install_dir: Path, relaunch: bool, lang: str) -> None:
        orig_stdout = sys.stdout
        orig_stderr = sys.stderr
        writer = QueueWriter(self._event_queue, passthrough=None)
        sys.stdout = writer  # type: ignore[assignment]
        sys.stderr = writer  # type: ignore[assignment]
        try:
            if action == "apply":
                # lang=self.selected_lang.get() -> idioma do patch E da UI
                run_patch(
                    install_dir,
                    dry_run=False,
                    relaunch=relaunch,
                    progress_cb=self._progress_from_worker,
                    lang=self.selected_lang.get() or lang,
                )
            else:
                run_restore(
                    install_dir,
                    relaunch=relaunch,
                    progress_cb=self._progress_from_worker,
                )
            self._event_queue.put(("done", True, None, action))
        except Exception as e:  # noqa: BLE001 - mostrar erro claro na UI
            message = f"{type(e).__name__}: {e}" if str(e) else repr(e)
            try:
                self._event_queue.put(
                    ("log", f"\n{self.t('log_error_prefix')} {message}\n")
                )
            except Exception:
                pass
            self._event_queue.put(("done", False, message, action))
        finally:
            sys.stdout = orig_stdout
            sys.stderr = orig_stderr

    def _progress_from_worker(self, pct, msg) -> None:
        try:
            pct_int = int(pct)
        except (TypeError, ValueError):
            pct_int = 0
        self._event_queue.put(("progress", pct_int, str(msg)))

    # ------------------------------------------------------------------
    # Drenagem da queue no thread principal (root.after)
    # ------------------------------------------------------------------

    def _drain_queue(self) -> None:
        try:
            while True:
                event = self._event_queue.get_nowait()
                kind = event[0]
                if kind == "log":
                    self._append_log(event[1])
                elif kind == "progress":
                    self._set_progress(event[1], event[2])
                elif kind == "done":
                    self._finish(event[1], event[2], event[3])
        except queue.Empty:
            pass
        except Exception:
            pass
        finally:
            try:
                self.after(40, self._drain_queue)
            except Exception:
                pass

    def _finish(self, success: bool, error: str | None, action: str) -> None:
        self._running = False
        self._set_buttons_running(False)
        self.refresh_status()

        if success:
            self._set_progress(100, self.t("stage_done"))
            if action == "apply":
                messagebox.showinfo(
                    self.t("dlg_apply_ok_title"),
                    self.t("dlg_apply_ok_msg"),
                    parent=self,
                )
            else:
                messagebox.showinfo(
                    self.t("dlg_restore_ok_title"),
                    self.t("dlg_restore_ok_msg"),
                    parent=self,
                )
        else:
            self._set_progress(0, self.t("stage_error"))
            messagebox.showerror(
                self.t("dlg_error_title"),
                self.t(
                    "dlg_generic_error_msg",
                    error=error or self.t("dlg_unknown_error"),
                ),
                parent=self,
            )

    # ------------------------------------------------------------------
    # Helpers de UI
    # ------------------------------------------------------------------

    def _set_progress(self, pct, msg) -> None:
        try:
            pct = max(0, min(100, int(pct)))
        except (TypeError, ValueError):
            pct = 0
        try:
            self.progress["value"] = pct
        except Exception:
            pass
        if msg is not None:
            self.stage_var.set(str(msg))

    def _append_log(self, text: str) -> None:
        if not text:
            return
        try:
            self.log_text.configure(state="normal")
            self.log_text.insert("end", text)
            self.log_text.see("end")
            self.log_text.configure(state="disabled")
        except Exception:
            pass

    def _clear_log(self) -> None:
        try:
            self.log_text.configure(state="normal")
            self.log_text.delete("1.0", "end")
            self.log_text.configure(state="disabled")
        except Exception:
            pass

    def _set_buttons_running(self, running: bool) -> None:
        self._running = running
        state_normal = "disabled" if running else "normal"
        try:
            self.apply_btn.configure(state=state_normal)
            self.browse_btn.configure(state=state_normal)
            self.relaunch_check.configure(state=state_normal)
            self.path_entry.configure(state=state_normal)
            self.backup_btn.configure(state=state_normal)
            if running:
                self.restore_btn.configure(state="disabled")
            # "Restaurar Original" e "Abrir pasta de backups" são
            # reavaliados em refresh_status (chamado após concluir).
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def _parse_lang_arg(argv: list[str]) -> str | None:
    """Suporta `--lang pt_BR` / `--lang en_US` / `--lang=...` (ex.: após UAC)."""
    for i, arg in enumerate(argv):
        if arg == "--lang" and i + 1 < len(argv):
            value = argv[i + 1]
            if value in SUPPORTED_LANGS:
                return value
        elif arg.startswith("--lang="):
            value = arg.split("=", 1)[1]
            if value in SUPPORTED_LANGS:
                return value
    return None


def main() -> None:
    enable_dpi_awareness()
    app = VivoOfficeKitApp()
    forced = _parse_lang_arg(list(sys.argv[1:]))
    if forced:
        app.set_language(forced)
    app.mainloop()


if __name__ == "__main__":
    main()
