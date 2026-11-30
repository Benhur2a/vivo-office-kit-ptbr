# vivo Office Kit — English & PT-BR Translator

<p align="center">
  <a href="#english"><strong>English</strong></a> &nbsp;|&nbsp;
  <a href="#português-brasil"><strong>Português (Brasil)</strong></a>
</p>

---

<a id="english"></a>

## English

Complete community **English (`en_US`)** and **Brazilian Portuguese (`pt_BR`)** translator for **vivo Office Kit** (**vivo办公套件 v7.0.6+**), the Windows desktop companion app for Chinese **OriginOS CN** devices (vivo X300 Pro, X200 Pro, X100 Ultra, iQOO, etc.).

It keeps **`IS_EXPORT=false`** to preserve **100% compatibility with Chinese OriginOS CN phones** — the patch is *surgical*, replacing only language/UI strings and built-in locale fallbacks without breaking pairing or altering core app behavior.

> **Disclaimer:** This is an **independent** open-source project with no affiliation, sponsorship, or endorsement from **vivo Mobile Communication Co., Ltd.** No proprietary vivo files are redistributed — the tool patches your local installation and creates an automatic backup before touching any file. Licensed under [MIT](LICENSE).

### What gets translated

- **Main Electron app** — unlocks built-in `en_US` and `pt_BR`, completes missing CN-only i18n keys (`213` for English / `486` for PT-BR), and injects a live DOM translator with **3,218 exact UI translations** + dynamic date/unit rules.
- **Settings language selector** — unlocked directly inside Settings.
- **Remote Control (`vivoControl`)** — switches default locale to `vus` (English) or `vpt_rBR` (PT-BR).
- **Screen Mirroring, Desktop Mode & Camera** — patches `vivoScreen.exe`, `PCMode.exe`, and `vCamera_core.dll` to load their embedded official `en-US.qm` or `pt-PT.qm` resources.
- **Phone Calls (`phoneCall`)** — translates `zh-CN.ini`.
- **Calendar, Tasks & Date Picker** — hides Chinese lunar day subtitles, fixes weekday headers (`Sun..Sat` / `Dom..Sáb`), formats date pickers cleanly (`YYYY/MM/DD`), translates all Repeat/Reminder/Priority dropdowns, and displays timezones with Latin city names.

### Quick Start (Recommended — 1 Click)

1. Download **`vivo-office-kit-translator.exe`** from [Releases](https://github.com/Benhur2a/vivo-office-kit-ptbr/releases).
2. Double-click the `.exe` and accept the Administrator (UAC) prompt (required to write to `C:\Program Files (x86)\pcsuite`).
3. Choose **English (US)** or **Português (Brasil)** in the app.
4. Click **Apply Translation**.
5. Done! vivo Office Kit will reopen automatically in your chosen language (and you can switch languages or restore the original anytime).

#### Windows SmartScreen notice

Because `vivo-office-kit-translator.exe` is an unsigned open-source executable, Windows SmartScreen may show *"Windows protected your PC"*. Click **More info → Run anyway**, verify the SHA-256 hash against `SHA256SUMS.txt` published in the Release, or inspect/run the Python source directly below.

```powershell
Get-FileHash -Algorithm SHA256 .\vivo-office-kit-translator.exe
```

### Run from source (Python)

Requires **Python 3.10+** on Windows (zero external dependencies; uses stdlib `tkinter`).

```bat
git clone https://github.com/Benhur2a/vivo-office-kit-ptbr.git
cd vivo-office-kit-ptbr

REM Bilingual GUI (auto-elevates UAC when needed):
python gui_patcher.py
```

CLI usage (run terminal as Administrator):

```bat
REM Test without modifying installed files (dry-run):
python patch_vivo_office_kit.py --dry-run --lang en_US
python patch_vivo_office_kit.py --dry-run --lang pt_BR

REM Apply English (US) and relaunch vivo Office Kit:
python patch_vivo_office_kit.py --apply --relaunch --lang en_US

REM Apply Português (Brasil) and relaunch:
python patch_vivo_office_kit.py --apply --relaunch --lang pt_BR

REM Restore original files from automatic backup:
python patch_vivo_office_kit.py --restore
```

### Restore original & FAQ

- **How to restore:** Open `vivo-office-kit-translator.exe` (or `python gui_patcher.py`) and click **Restore Original** — automatic backups are stored in `%LOCALAPPDATA%\vivo-office-kit-ptbr\backups`.
- **What happens when vivo Office Kit updates?** Just run the translator again and click **Apply**. The patcher is idempotent: when a new app version is detected, it archives the previous backup, backs up the new original files, and re-applies the translation.
- **Does Desktop Mode (`PCMode`) work on every phone?** This patch translates Desktop Mode's UI, but enabling Desktop Mode itself depends on your phone's OriginOS ROM reporting support (`is_support_pc_mode: true`).

---

<a id="português-brasil"></a>

## Português (Brasil)

Tradução comunitária **completa em Português do Brasil (`pt_BR`) e Inglês (`en_US`)** para o **vivo Office Kit** (**vivo办公套件 v7.0.6+**), o aplicativo oficial de computador para celulares chineses **OriginOS CN** (vivo X300 Pro, X200 Pro, X100 Ultra, iQOO, etc.).

Mantém **`IS_EXPORT=false`** para preservar **100% de compatibilidade com celulares chineses OriginOS CN** — o patch é *cirúrgico*, alterando apenas traduções e fallbacks de idioma sem quebrar o pareamento nem o funcionamento original do app.

> **Aviso legal:** projeto **independente**, sem vínculo, patrocínio ou aprovação da **vivo Mobile Communication Co., Ltd.** Nenhum arquivo proprietário da vivo é redistribuído — o patcher atua apenas localmente e cria backup automático antes de qualquer alteração. Licença [MIT](LICENSE).

### O que é traduzido

- **Interface principal (Electron)** — ativa `pt_BR` ou `en_US` nativo, completa as chaves exclusivas da versão chinesa (`486` em PT-BR / `213` em inglês) e injeta tradutor dinâmico de DOM com **3.218 traduções de interface** + regras de datas e contadores.
- **Seletor de idiomas nas Configurações** — desbloqueado diretamente na tela de Configurações.
- **Controle Remoto (`vivoControl`)** — traduzido para `vpt_rBR` (PT-BR) ou `vus` (EN-US).
- **Espelhamento de Tela, Modo Desktop e Câmera** — aplica os recursos nativos embutidos `pt-PT.qm` ou `en-US.qm` em `vivoScreen.exe`, `PCMode.exe` e `vCamera_core.dll`.
- **Chamadas (`phoneCall`)** — traduzido via `zh-CN.ini`.
- **Calendário, Tarefas e Seletor de datas** — remove legendas lunares chinesas, corrige dias da semana (`Dom..Sáb` / `Sun..Sat`), corrige o layout do seletor (`AAAA/MM/DD`), traduz os menus de Repetição/Lembrete/Prioridade e mostra fusos horários em alfabeto latino.

### Como usar (Recomendado — 1 clique)

1. Baixe **`vivo-office-kit-translator.exe`** na aba de [Releases](https://github.com/Benhur2a/vivo-office-kit-ptbr/releases).
2. Dê duplo clique e aceite a permissão de Administrador (UAC).
3. Escolha **Português (Brasil)** ou **English (US)** na tela.
4. Clique em **Aplicar Tradução**.
5. Pronto! O vivo Office Kit reabre automaticamente traduzido (e você pode alternar entre PT-BR/Inglês ou restaurar o original quando quiser).

#### Aviso do Windows SmartScreen

Como é um executável open-source sem certificado pago, o Windows pode exibir *"O Windows protegeu seu computador"*. Clique em **Mais informações → Executar assim mesmo**, confira o hash no `SHA256SUMS.txt` da Release ou rode diretamente pelo código-fonte Python.

### Como rodar pelo código-fonte (Python)

Pré-requisito: **Python 3.10+** no Windows (**zero dependências externas**).

```bat
git clone https://github.com/Benhur2a/vivo-office-kit-ptbr.git
cd vivo-office-kit-ptbr

REM Interface gráfica bilíngue (pede UAC automaticamente):
python gui_patcher.py
```

Via terminal (como Administrador):

```bat
REM Simula sem modificar nada:
python patch_vivo_office_kit.py --dry-run --lang pt_BR

REM Aplica em Português (Brasil) e reabre o app:
python patch_vivo_office_kit.py --apply --relaunch --lang pt_BR

REM Aplica em English (US) e reabre o app:
python patch_vivo_office_kit.py --apply --relaunch --lang en_US

REM Restaura os arquivos originais do backup:
python patch_vivo_office_kit.py --restore
```

### Restauração e FAQ

- **Como restaurar o original:** abra `vivo-office-kit-translator.exe` (ou `python gui_patcher.py`) e clique em **Restaurar Original**. O backup automático fica em `%LOCALAPPDATA%\vivo-office-kit-ptbr\backups`.
- **E se o vivo Office Kit atualizar?** Basta abrir o tradutor novamente e clicar em **Aplicar**. O patcher detecta a nova versão, arquiva o backup anterior e reaplica a tradução com segurança.
- **Modo Desktop (`PCMode`) funciona em qualquer aparelho?** A interface fica traduzida, mas o recurso depende de suporte liberado na ROM OriginOS do celular (`is_support_pc_mode: true`).

---

## Build `.exe` locally / Compilar localmente

```bat
build_exe.bat
```

Automated Windows builds and Releases are configured in [`.github/workflows/build-release.yml`](.github/workflows/build-release.yml).

## License / Licença

[MIT](LICENSE) © 2026 vivo Office Kit Translator Contributors.
