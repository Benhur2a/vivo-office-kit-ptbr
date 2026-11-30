<div align="center">

# 🚀 vivo Office Kit Translator

**Português (Brasil) + English (US)** para o **vivo Office Kit** (`vivo办公套件`) — o aplicativo de desktop para celulares chineses **OriginOS CN**.

Tradução cirúrgica, com backup automático e sem quebrar o pareamento nem o `IS_EXPORT=false`.

<table>
  <tr>
    <td align="center" valign="middle">
      <a href="https://github.com/Benhur2a/vivo-office-kit-translator/releases/latest">
        <img src="https://img.shields.io/github/v/release/Benhur2a/vivo-office-kit-translator?style=for-the-badge&label=DOWNLOAD&color=2ea44f&logo=windows&logoColor=white" alt="Baixar a versão mais recente" width="400">
      </a>
    </td>
    <td align="center" valign="middle">
      <img src="docs/lula.gif" alt="Lula fazendo um coração" width="150">
    </td>
  </tr>
</table>

<br>

### 🌍 WANT A TRANSLATION IN YOUR LANGUAGE?

**LET ME KNOW AT MY EMAIL:** [**matheusbenhur212@gmail.com**](mailto:matheusbenhur212@gmail.com)

</div>

---

## 📸 Screenshots

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/app-en.png" alt="vivo Office Kit em inglês" width="100%"><br>
      <sub><b>vivo Office Kit — English (US)</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/app-pt.png" alt="vivo Office Kit em português" width="100%"><br>
      <sub><b>vivo Office Kit — Português (Brasil)</b></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/translator-en.png" alt="Tradutor em inglês" width="72%"><br>
      <sub><b>Translator — English (US)</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/translator-pt.png" alt="Tradutor em português" width="72%"><br>
      <sub><b>Tradutor — Português (Brasil)</b></sub>
    </td>
  </tr>
</table>

---

## 🇧🇷 Português (Brasil)

### ✨ Por que usar?

O **vivo Office Kit** oficial é excelente para quem usa celular chinês **OriginOS CN**, mas a interface só vem em chinês. Este projeto aplica uma tradução comunitária **PT-BR** e **EN-US** diretamente nos arquivos locais do aplicativo:

- sem reinstalar o vivo Office Kit;
- sem alterar o pareamento com o celular;
- com backup automático antes de qualquer mudança;
- com opção de restaurar o original a qualquer momento.

### ⚡ Instalar em 3 passos

1. **Baixe o tradutor** na [Release mais recente](https://github.com/Benhur2a/vivo-office-kit-translator/releases/latest).
2. **Feche o vivo Office Kit** e execute `vivo-office-kit-translator.exe` como **Administrador**.
3. Escolha **Português (Brasil)** ou **English (US)**, clique em **Apply** e aguarde o app reabrir traduzido.

> 💡 **Dica:** se o Windows exibir *“O Windows protegeu seu PC”*, clique em **Mais informações → Executar assim mesmo**. O executável é open-source e sem certificado pago.

> ⚠️ **Importante:** quando o vivo Office Kit atualizar, a tradução será substituída. Basta abrir o tradutor e aplicar novamente — ele detecta a nova versão, arquiva o backup antigo e reaplica.

> ↩️ **Desfazer:** abra o tradutor e clique em **Restaurar Original**. O backup fica em `%LOCALAPPDATA%\vivo-office-kit-ptbr\backups`.

### 🧩 O que é traduzido

| Área | O que muda |
|---|---|
| **Interface principal (Electron)** | `pt_BR` / `en_US` nativo, chaves exclusivas da versão chinesa e **3.300+ strings de UI** em tempo real |
| **Configurações** | Seletor de idiomas desbloqueado direto nas Configurações |
| **Calendário, Tarefas e Date Picker** | Dias da semana, meses, fusos, menus de repetição, lembrete e prioridade; legendas lunares chinesas ocultas |
| **Gravador** | Menus, transcrição, resumos por IA, renomear, exportar e busca |
| **Notas (TinyMCE)** | Editor, barra de ferramentas e diálogos |
| **Controle Remoto (`vivoControl`)** | Locale `vpt_rBR` / `vus` |
| **Espelhamento, Modo Desktop e Câmera** | Recursos nativos `pt-PT.qm` / `en-US.qm` em `vivoScreen.exe`, `PCMode.exe` e `vCamera_core.dll` |
| **Chamadas (`phoneCall`)** | `zh-CN.ini` traduzido |
| **Janelas auxiliares** | Splash, PDF, compartilhamento e child windows |

### 🎯 Isso é para mim?

**Sim**, se você usa a versão **chinesa** do vivo Office Kit (OriginOS CN) e quer a interface em português ou inglês.

**Não é necessário** se você usa a versão **global/internacional**, que já vem em inglês.

### 🛠️ Solução de problemas

| Problema | Solução |
|---|---|
| **“Instalação não encontrada”** | Confirme que o vivo Office Kit está em `C:\Program Files (x86)\pcsuite` e execute o tradutor como Administrador. |
| **Continua em chinês** | Feche o app, execute o tradutor novamente e clique em **Apply**. Verifique se a versão é **7.0.6+**. |
| **A tradução sumiu após atualizar** | Normal. Rode o tradutor e aplique de novo; o backup antigo é arquivado automaticamente. |
| **“O Windows protegeu seu PC”** | Clique em **Mais informações → Executar assim mesmo** e confira o SHA-256 no `SHA256SUMS.txt` da Release. |
| **Modo Desktop não abre** | A interface é traduzida, mas o recurso depende do suporte da ROM do celular (`is_support_pc_mode: true`). |
| **Algum texto ficou em chinês** | Abra uma [issue](https://github.com/Benhur2a/vivo-office-kit-translator/issues) com um print e a versão do app. |

### ❓ FAQ

<details>
<summary><strong>O patch quebra o pareamento com o celular?</strong></summary>
Não. O projeto mantém <code>IS_EXPORT=false</code> e altera apenas textos, locales e fallbacks de idioma.
</details>

<details>
<summary><strong>Posso alternar entre português e inglês?</strong></summary>
Sim. Abra o tradutor, escolha o outro idioma e clique em <strong>Apply</strong>.
</details>

<details>
<summary><strong>Onde ficam os backups?</strong></summary>
Em <code>%LOCALAPPDATA%\vivo-office-kit-ptbr\backups</code>. Backups de versões anteriores ficam em subpastas <code>prev_&lt;timestamp&gt;</code>.
</details>

<details>
<summary><strong>Funciona na versão global do vivo Office Kit?</strong></summary>
Não é o foco. A versão global já vem em inglês; este projeto é para a versão chinesa.
</details>

### 🧑‍💻 Rodar pelo código-fonte

Requisitos: **Python 3.10+** no Windows, sem dependências externas (usa `tkinter` da stdlib).

```bat
git clone https://github.com/Benhur2a/vivo-office-kit-translator.git
cd vivo-office-kit-translator

REM Interface gráfica:
python gui_patcher.py

REM Teste sem modificar nada:
python patch_vivo_office_kit.py --dry-run --lang pt_BR
python patch_vivo_office_kit.py --dry-run --lang en_US

REM Aplicar e reabrir:
python patch_vivo_office_kit.py --apply --relaunch --lang pt_BR
python patch_vivo_office_kit.py --apply --relaunch --lang en_US

REM Restaurar original:
python patch_vivo_office_kit.py --restore
```

### 📦 Compilar o `.exe`

```bat
build_exe.bat
```

O workflow do GitHub Actions também gera o executável e publica a Release automaticamente ao enviar uma tag `v*`.

### ⚖️ Aviso legal

Projeto **independente**, sem vínculo, patrocínio ou aprovação da **vivo Mobile Communication Co., Ltd.** Nenhum arquivo proprietário da vivo é redistribuído. O tradutor atua localmente, cria backup automático e é distribuído sob a licença [MIT](LICENSE).

---

## 🇺🇸 English (US)

### ✨ Why use it?

The official **vivo Office Kit** only ships with a Chinese interface for **OriginOS CN** phones. This community project applies a **PT-BR** and **EN-US** translation directly to your local installation:

- no need to reinstall vivo Office Kit;
- no changes to phone pairing;
- automatic backup before touching any file;
- restore the original at any time.

### ⚡ Install in 3 steps

1. **Download the translator** from the [latest Release](https://github.com/Benhur2a/vivo-office-kit-translator/releases/latest).
2. **Close vivo Office Kit** and run `vivo-office-kit-translator.exe` as **Administrator**.
3. Choose **English (US)** or **Português (Brasil)**, click **Apply**, and wait for the app to reopen translated.

> 💡 **Tip:** if Windows shows *“Windows protected your PC”*, click **More info → Run anyway**. The executable is open-source and unsigned.

> ⚠️ **Important:** after a vivo Office Kit update, the translation is replaced. Just run the translator and apply again — it detects the new version, archives the old backup, and reapplies.

> ↩️ **Undo:** open the translator and click **Restore Original**. Backups live in `%LOCALAPPDATA%\vivo-office-kit-ptbr\backups`.

### 🧩 What gets translated

| Area | What changes |
|---|---|
| **Main Electron UI** | Native `en_US` / `pt_BR`, missing CN-only keys, and **3,300+ live UI strings** |
| **Settings** | Language selector unlocked inside Settings |
| **Calendar, Tasks & Date Picker** | Weekdays, months, timezones, repeat/reminder/priority menus; Chinese lunar subtitles hidden |
| **Recorder** | Menus, transcription, AI summaries, rename, export, and search |
| **Notes (TinyMCE)** | Editor, toolbar, and dialogs |
| **Remote Control (`vivoControl`)** | `vus` / `vpt_rBR` locale |
| **Mirroring, Desktop Mode & Camera** | Official `en-US.qm` / `pt-PT.qm` resources in `vivoScreen.exe`, `PCMode.exe`, and `vCamera_core.dll` |
| **Phone Calls (`phoneCall`)** | Translated `zh-CN.ini` |
| **Auxiliary windows** | Splash, PDF, sharing, and child windows |

### 🎯 Is this for me?

**Yes**, if you use the **Chinese** version of vivo Office Kit (OriginOS CN) and want an English or Portuguese interface.

**No** if you use the **global/international** version, which already ships in English.

### 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| **“Installation not found”** | Make sure vivo Office Kit is installed at `C:\Program Files (x86)\pcsuite` and run the translator as Administrator. |
| **Still in Chinese** | Close the app, run the translator again, and click **Apply**. Check that the app version is **7.0.6+**. |
| **Translation disappeared after an update** | Expected. Run the translator and apply again; the previous backup is archived automatically. |
| **“Windows protected your PC”** | Click **More info → Run anyway** and verify the SHA-256 in the Release `SHA256SUMS.txt`. |
| **Desktop Mode won’t open** | The UI is translated, but the feature depends on your phone ROM (`is_support_pc_mode: true`). |
| **Some text is still Chinese** | Open an [issue](https://github.com/Benhur2a/vivo-office-kit-translator/issues) with a screenshot and the app version. |

### ❓ FAQ

<details>
<summary><strong>Does it break phone pairing?</strong></summary>
No. The project keeps <code>IS_EXPORT=false</code> and only changes text, locales, and language fallbacks.
</details>

<details>
<summary><strong>Can I switch between Portuguese and English?</strong></summary>
Yes. Open the translator, choose the other language, and click <strong>Apply</strong>.
</details>

<details>
<summary><strong>Where are the backups?</strong></summary>
In <code>%LOCALAPPDATA%\vivo-office-kit-ptbr\backups</code>. Previous version backups are stored in <code>prev_&lt;timestamp&gt;</code> subfolders.
</details>

<details>
<summary><strong>Does it work on the global version?</strong></summary>
Not the focus. The global version already ships in English; this project targets the Chinese version.
</details>

### 🧑‍💻 Run from source

Requires **Python 3.10+** on Windows, with no external dependencies (uses stdlib `tkinter`).

```bat
git clone https://github.com/Benhur2a/vivo-office-kit-translator.git
cd vivo-office-kit-translator

REM GUI:
python gui_patcher.py

REM Dry-run:
python patch_vivo_office_kit.py --dry-run --lang en_US
python patch_vivo_office_kit.py --dry-run --lang pt_BR

REM Apply and relaunch:
python patch_vivo_office_kit.py --apply --relaunch --lang en_US
python patch_vivo_office_kit.py --apply --relaunch --lang pt_BR

REM Restore original:
python patch_vivo_office_kit.py --restore
```

### 📦 Build the `.exe`

```bat
build_exe.bat
```

The GitHub Actions workflow also builds the executable and publishes a Release automatically when a `v*` tag is pushed.

### ⚖️ Disclaimer

Independent open-source project, not affiliated with, sponsored by, or endorsed by **vivo Mobile Communication Co., Ltd.** No proprietary vivo files are redistributed. The tool patches your local installation, creates an automatic backup, and is licensed under [MIT](LICENSE).

---

<div align="center">

**[⬇️ Download the latest Release](https://github.com/Benhur2a/vivo-office-kit-translator/releases/latest)**

Feito com ❤️ pela comunidade · Made with ❤️ by the community

</div>
