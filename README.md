# vivo Office Kit — Tradução PT-BR

Tradução comunitária **completa em Português do Brasil (PT-BR)** para o
**vivo Office Kit** (**vivo办公套件 v7.0.6+**), o aplicativo de computador
que conecta aparelhos chineses **OriginOS CN** (vivo X300 Pro, X200 Pro,
X100 Ultra, iQOO, etc.) ao PC.

Mantém **`IS_EXPORT=false`** para **100% de compatibilidade com celulares
chineses OriginOS CN** — a tradução é *cirúrgica*: apenas strings de idioma
são substituídas, sem alterar lógica, sem desbloquear recursos proibidos e
sem mudar o comportamento do app.

> **Aviso legal:** este é um projeto **independente**, sem vínculo,
> patrocínio ou aprovação da **vivo Mobile Communication Co., Ltd.**
> O projeto **não redistribui nenhum arquivo proprietário da vivo** —
> ele apenas modifica, localmente, arquivos já instalados na sua máquina.
> Licença [MIT](LICENSE).

---

## O que é

A ferramenta aplica (e reverte) um patch local sobre a instalação do
vivo Office Kit, traduzindo a interface para PT-BR enquanto preserva a
compatibilidade total com aparelhos OriginOS chineses.

- Backup automático dos arquivos originais antes de qualquer alteração.
- Restauração 1-clique do original.
- Executável Windows standalone (`vivo-office-kit-ptbr.exe`, sem instalar Python)
  ou uso direto pelo código-fonte.

## O que é traduzido

- **Interface principal (Electron)** — desbloqueia **pt_BR nativo** +
  **486 chaves exclusivas da versão CN** + **3.218 traduções de UI** +
  **tradutor dinâmico de DOM** (textos renderizados em tempo real).
- **Seletor de idiomas liberado nas Configurações.**
- **Controle Remoto (vivoControl).**
- **Espelhamento de Tela, Modo Desktop e Câmera** — vivoScreen, PCMode e
  vCamera via **pt-PT.qm nativo embutido**.
- **Chamadas (phoneCall).**
- **Calendário, Tarefas e Seletor de datas** — sem datas lunares chinesas;
  **fusos horários em alfabeto latino**.

---

## Como usar (Recomendado — 1 clique)

1. Baixe **`vivo-office-kit-ptbr.exe`** na página de
   [Releases](../../releases) deste repositório.
2. Execute o arquivo. Se o Windows perguntar, permita **Administrador**
   (o app solicita elevação UAC automaticamente; a pasta de instalação do
   vivo Office Kit exige permissão de escrita).
3. Confira se a pasta de instalação foi detectada automaticamente
   (caso contrário, clique em **Procurar...**).
4. Clique em **Aplicar Tradução PT-BR**.
5. Pronto! Se a opção **Abrir o vivo Office Kit automaticamente após
   concluir** estiver marcada, o app reabre já em PT-BR.

### Aviso do Windows SmartScreen

Como este é um **executável open-source sem certificado pago**, o Windows
**SmartScreen** pode exibir um aviso do tipo *"O Windows protegeu seu
computador"*. Isso é esperado para apps novos sem assinatura comercial.

Para prosseguir com segurança:

1. Clique em **Mais informações**.
2. Clique em **Executar assim mesmo**.

**Como verificar o código ou evitar o aviso:**

- O código-fonte completo está neste repositório; nada é baixado em tempo
  de execução e nenhum arquivo proprietário é incluído no `.exe`.
- Verifique o hash SHA-256 publicado junto ao executável
  (`dist/SHA256SUMS.txt` / `SHA256SUMS.txt` na Release):
  ```powershell
  Get-FileHash -Algorithm SHA256 .\vivo-office-kit-ptbr.exe
  ```
- **Compile você mesmo** a partir do código-fonte (veja abaixo) ou rode
  direto com Python, sem precisar do `.exe`.

---

## Como rodar pelo código-fonte (Python)

Pré-requisitos: **Python 3.10+** (recomendado 3.12/3.14) no Windows,
com **tkinter** (incluído na instalação padrão). **Zero dependências externas.**

```bat
git clone https://github.com/Benhur2a/vivo-office-kit-ptbr.git
cd vivo-office-kit-ptbr

REM Interface gráfica (com elevação UAC automática se necessário):
python gui_patcher.py
```

### Interface gráfica

```bat
python gui_patcher.py
```

Tema escuro, detecção automática da instalação, progresso em tempo real,
log rolável, backup/restauração e elevação UAC.

### CLI (linha de comando)

Execute como **Administrador**. A lógica fica em `patch_vivo_office_kit.py`:

```bat
REM Simula tudo sem alterar nada (gera arquivos em .\staged):
python patch_vivo_office_kit.py --dry-run

REM Aplica a tradução (faz backup antes):
python patch_vivo_office_kit.py --apply

REM Aplica e reabre o vivo Office Kit ao final:
python patch_vivo_office_kit.py --apply --relaunch

REM Restaura os arquivos originais do backup:
python patch_vivo_office_kit.py --restore

REM Pasta de instalação customizada:
python patch_vivo_office_kit.py --apply --install-dir "C:\Program Files (x86)\pcsuite"
```

Flags: `--dry-run`, `--apply`, `--relaunch`, `--restore`, `--install-dir`.

---

## Como restaurar o original

- Na interface gráfica (`vivo-office-kit-ptbr.exe` ou `python gui_patcher.py`), clique em **Restaurar Original**
  (habilitado quando há backup).
- Pela CLI: `python patch_vivo_office_kit.py --restore` (como Administrador).

**Backup automático:** antes de aplicar a tradução, os arquivos originais
são salvos. No `.exe` (e para usuários finais), o backup fica em:

```
%LOCALAPPDATA%\vivo-office-kit-ptbr\backups
```

> Quando rodando pelo código-fonte com `backups\pcsuite_app.asar` local
> na pasta do projeto, o backup de desenvolvimento usa `.\backups`.

A restauração devolve `app.asar`, `vivoControl`, `phoneCall`, módulos Qt
(`vivoScreen`, `PCMode`, `vCamera`) e a configuração de idioma do usuário
ao estado original.

---

## FAQ

**O que fazer quando o vivo Office Kit atualizar?**
Atualizações do app podem sobrescrever os arquivos traduzidos. Abra o
vivo Office Kit — ou este app — e clique novamente em **Aplicar Tradução
PT-BR**. O patcher é idempotente: se detectar uma nova versão, arquiva o
backup anterior, recria os arquivos a partir do original e reaplica a
tradução. Versões diferentes da testada (**v7.0.6**) exibem um aviso
amigável, mas a tradução geralmente funciona.

**Preciso de Administrador?**
Sim, para gravar na pasta de instalação. O app solicita elevação **UAC**
automaticamente (ou execute como Administrador manualmente).

**Modo Desktop / PCMode funciona no meu aparelho?**
A tradução é aplicada, mas o **Modo Desktop / PCMode depende do suporte da
ROM do seu celular** (OriginOS CN). Em aparelhos/regiões sem esse recurso
na ROM, o texto fica traduzido mas a função pode não estar disponível —
isso independe deste projeto.

**Espelhamento de Tela e Câmera estão traduzidos?**
Sim — vivoScreen, PCMode e vCamera são traduzidos via **pt-PT.qm nativo
embutido**. A disponibilidade da função, novamente, depende da ROM.

**E o SmartScreen?**
Veja a seção [Aviso do Windows SmartScreen](#aviso-do-windows-smartscreen).

**Nada muda após aplicar?**
Confirme que houve elevação de Administrador, que a pasta de instalação
está correta e reabra o app. Verifique o log da ferramenta. Você sempre
pode **Restaurar Original**.

**O app vem em outra pasta?**
Clique em **Procurar...** e selecione a pasta que contém
`resources\app.asar` e `vivoControl\resources\app.asar`.

---

## Como compilar o executável (PyInstaller)

```bat
build_exe.bat
```

Ou manualmente (com `pyinstaller` instalado):

```bat
pyinstaller --noconfirm --clean --onefile --noconsole --uac-admin ^
  --name vivo-office-kit-ptbr ^
  --add-data "translations_extra_ptbr.json;." ^
  --add-data "ui_dom_dict_ptbr.json;." ^
  --add-data "ptbr_dom_translator_template.js;." ^
  gui_patcher.py
```

Gera `dist\vivo-office-kit-ptbr.exe`. Também há automação no GitHub Actions
(`.github/workflows/build-release.yml`): em pushes de tags `v*` (ou
`workflow_dispatch`), compila no `windows-latest`, gera `SHA256SUMS.txt`
e publica na Release.

---

## Estrutura do repositório

```
gui_patcher.py                  # Interface gráfica (tkinter + ttk, stdlib)
patch_vivo_office_kit.py        # Motor de patch cirúrgico (ASAR/Qt/config)
translations_extra_ptbr.json    # 486 chaves CN + complementos PT-BR
ui_dom_dict_ptbr.json           # Dicionário PT-BR para o tradutor de DOM
ptbr_dom_translator_template.js # Template do tradutor dinâmico de DOM
build_exe.bat                   # Build do .exe com PyInstaller
.github/workflows/build-release.yml
LICENSE                         # MIT
```

---

## Licença

[MIT](LICENSE) © 2026 vivo Office Kit PT-BR Contributors.

Projeto independente, sem vínculo com a **vivo Mobile Communication Co.,
Ltd.**. Nenhum arquivo proprietário da vivo é redistribuído.
