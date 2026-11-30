#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
vivo Office Kit — Tradução PT-BR
================================

Interface gráfica moderna (tema escuro) para aplicar/restaurar a tradução
comunitária PT-BR do vivo Office Kit (vivo办公套件).

Feito SOMENTE com a biblioteca padrão do Python (tkinter + ttk).
ZERO dependências externas. Compatível com PyInstaller (--onefile --noconsole).

A lógica de patch fica em ``patch_vivo_office_kit.py``; este módulo apenas
orquestra a UI, threading, progresso, log em tempo real e elevação UAC.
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
    PATCHER_VERSION,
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
WINDOW_WIDTH = 700
WINDOW_HEIGHT = 580
MIN_WIDTH = 640
MIN_HEIGHT = 520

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
    """Janela principal da interface de tradução PT-BR."""

    def __init__(self) -> None:
        super().__init__()

        self.title(WINDOW_TITLE)
        self.configure(bg=C_BG)
        self.minsize(MIN_WIDTH, MIN_HEIGHT)

        # Estado
        self._event_queue: "queue.Queue[tuple]" = queue.Queue()
        self._running = False
        self._last_action = "apply"
        self.detected_version = ""

        self.install_dir = tk.StringVar(master=self, value="")
        self.relaunch_after = tk.BooleanVar(master=self, value=True)

        self._build_styles()
        self._build_layout()
        self._detect_installation()
        self._center_window(WINDOW_WIDTH, WINDOW_HEIGHT)

        # Loop de drenagem da queue (thread-safety no Tkinter)
        self.after(40, self._drain_queue)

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
        self._build_install_card(outer)
        self._build_options(outer)
        self._build_buttons(outer)
        self._build_progress(outer)
        self._build_log(outer)

        footer = ttk.Label(
            outer,
            text="Projeto independente, sem vínculo com a vivo Mobile Communication Co., Ltd. "
                 "• Licença MIT",
            style="Footer.TLabel",
        )
        footer.pack(fill="x", pady=(8, 0))

    def _build_header(self, parent: ttk.Frame) -> None:
        header = ttk.Frame(parent, style="TFrame")
        header.pack(fill="x", pady=(0, 12))

        left = ttk.Frame(header, style="TFrame")
        left.pack(side="left", fill="x", expand=True)

        ttk.Label(left, text=WINDOW_TITLE, style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            left,
            text=f"Patcher v{PATCHER_VERSION} • vivo Office Kit v{TESTED_APP_VERSION}+ • PT-BR",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        # Badge de status colorido
        self.badge = tk.Label(
            header,
            text="Verificando...",
            bg=C_ACCENT,
            fg="#ffffff",
            font=(FONT_FAMILY, 9, "bold"),
            padx=10,
            pady=4,
        )
        self.badge.pack(side="right", anchor="n")

    def _build_install_card(self, parent: ttk.Frame) -> None:
        card = tk.Frame(
            parent, bg=C_CARD, highlightbackground=C_BORDER,
            highlightthickness=1, bd=0,
        )
        card.pack(fill="x", pady=(0, 10))

        inner = tk.Frame(card, bg=C_CARD)
        inner.pack(fill="x", padx=14, pady=12)

        ttk.Label(inner, text="Instalação", style="CardTitle.TLabel").pack(anchor="w")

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
            path_row, text="Procurar...", style="Ghost.TButton",
            command=self.on_browse,
        )
        self.browse_btn.pack(side="right")

        # Versão detectada + aviso amigável
        self.version_var = tk.StringVar(master=self, value="Versão detectada: —")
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
            text="Abrir o vivo Office Kit automaticamente após concluir",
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
            buttons, text="Aplicar Tradução PT-BR", style="Accent.TButton",
            command=lambda: self.start_action("apply"),
        )
        self.apply_btn.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.restore_btn = ttk.Button(
            buttons, text="Restaurar Original", style="Restore.TButton",
            command=lambda: self.start_action("restore"), state="disabled",
        )
        self.restore_btn.grid(row=0, column=1, sticky="ew", padx=(8, 0))

        # Botão discreto para abrir a pasta de backups (quando existir)
        self.backup_btn = ttk.Button(
            buttons, text="Abrir pasta de backups", style="Ghost.TButton",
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

        self.stage_var = tk.StringVar(master=self, value="Pronto.")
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

        self._append_log(
            f"vivo Office Kit — Tradução PT-BR (patcher v{PATCHER_VERSION})\n"
            f"Pronto. Clique em 'Aplicar Tradução PT-BR' para começar.\n"
        )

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
        app_version = str(status.get("app_version") or "").strip()
        if not app_version or app_version in ("Desconhecida", "desconhecida", "?"):
            app_version = self.detected_version or app_version or "Desconhecida"
        if not app_version:
            app_version = "Desconhecida"

        self.version_var.set(
            f"Versão detectada: {app_version}  •  testado em v{TESTED_APP_VERSION}"
        )

        known_version = app_version not in ("Desconhecida", "desconhecida", "", "?")
        if known_version and app_version != TESTED_APP_VERSION:
            self.version_warning_var.set(
                f"⚠ Aviso: versão detectada (v{app_version}) é diferente da versão "
                f"testada (v{TESTED_APP_VERSION}). A tradução foi validada para "
                f"v{TESTED_APP_VERSION}; provavelmente funciona, mas não é garantida. "
                "Faça backup antes."
            )
        else:
            self.version_warning_var.set("")

        # Badge de status
        if not installed:
            badge_text, badge_color = "Instalação não encontrada", C_ERROR
        elif is_patched:
            badge_text, badge_color = "Traduzido em PT-BR", C_SUCCESS
        else:
            badge_text, badge_color = "Pronto para traduzir", C_ACCENT
        self.badge.configure(text=badge_text, bg=badge_color)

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
                title="Selecionar pasta de instalação do vivo Office Kit",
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
                "Erro", f"Não foi possível abrir a pasta de backups:\n{e}",
                parent=self,
            )

    def start_action(self, action: str) -> None:
        if self._running:
            return

        raw = self.install_dir.get().strip()
        if not raw:
            messagebox.showwarning(
                "Pasta não selecionada",
                "Selecione a pasta de instalação do vivo Office Kit.",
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

        self._running = True
        self._last_action = action
        self._set_buttons_running(True)
        self._clear_log()
        self._set_progress(0, "Iniciando...")

        titulo = "Aplicando tradução PT-BR" if action == "apply" else "Restaurando original"
        self._append_log(f"\n=== {titulo} ===\n")
        self._append_log(f"Pasta de instalação: {install_dir}\n")
        self._append_log(f"Reabrir automaticamente após concluir: {'sim' if relaunch else 'não'}\n\n")

        worker = threading.Thread(
            target=self._worker,
            args=(action, install_dir, relaunch),
            daemon=True,
            name=f"vivo-worker-{action}",
        )
        worker.start()

    def _handle_elevation(self) -> None:
        ok = request_uac_elevation()
        if ok:
            # Fechar instância não-elevada; a nova instância roda como admin.
            try:
                self.destroy()
            except Exception:
                pass
            sys.exit(0)
        else:
            messagebox.showerror(
                "Permissão de Administrador",
                "Esta operação precisa de privilégios de Administrador para "
                "gravar na pasta de instalação do vivo Office Kit.\n\n"
                "Uma solicitação de elevação (UAC) foi enviada ao Windows; "
                "clique em 'Sim' na janela do Windows.\n\n"
                "Se a janela não apareceu ou você cancelou, clique novamente "
                "e aceite a elevação — ou execute o app como Administrador.",
                parent=self,
            )

    # ------------------------------------------------------------------
    # Worker thread (stdout capturado em tempo real)
    # ------------------------------------------------------------------

    def _worker(self, action: str, install_dir: Path, relaunch: bool) -> None:
        orig_stdout = sys.stdout
        orig_stderr = sys.stderr
        writer = QueueWriter(self._event_queue, passthrough=None)
        sys.stdout = writer  # type: ignore[assignment]
        sys.stderr = writer  # type: ignore[assignment]
        try:
            if action == "apply":
                run_patch(
                    install_dir,
                    dry_run=False,
                    relaunch=relaunch,
                    progress_cb=self._progress_from_worker,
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
                self._event_queue.put(("log", f"\n[ERRO] {message}\n"))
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
            self._set_progress(100, "Concluído!")
            if action == "apply":
                messagebox.showinfo(
                    "Tradução aplicada",
                    "Tradução PT-BR aplicada com sucesso!\n\n"
                    "O vivo Office Kit será reaberto conforme a opção escolhida.\n"
                    "Um backup dos arquivos originais foi salvo.",
                    parent=self,
                )
            else:
                messagebox.showinfo(
                    "Original restaurado",
                    "Arquivos originais restaurados com sucesso!",
                    parent=self,
                )
        else:
            self._set_progress(0, "Ocorreu um erro.")
            messagebox.showerror(
                "Erro",
                f"Ocorreu um erro:\n\n{error or 'Erro desconhecido.'}\n\n"
                "Consulte a caixa de log para detalhes.",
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


def main() -> None:
    enable_dpi_awareness()
    app = VivoOfficeKitApp()
    app.mainloop()


if __name__ == "__main__":
    main()
