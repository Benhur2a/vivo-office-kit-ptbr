;(function () {
  if (typeof window === "undefined" || window.__VIVO_PTBR_DOM_INIT__) return;
  window.__VIVO_PTBR_DOM_INIT__ = true;

  var EXACT = __EXACT_DICT_JSON__;

  var WEEKDAY_SHORT = {
    "一": "Seg", "二": "Ter", "三": "Qua", "四": "Qui", "五": "Sex", "六": "Sáb", "日": "Dom", "天": "Dom"
  };
  var MONTH_SHORT = ["", "Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"];

  function isPtBrActive() {
    try {
      if (window.__vivoCurrentLang) return window.__vivoCurrentLang === "pt_BR";
    } catch (e) {}
    return true;
  }

  var CJK_RE = /[\u4e00-\u9fff]/;

  var PATTERNS = [
    // Dates & Calendar headers
    [/^(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日(?:\s*星期([一二三四五六日天])|\s*周([一二三四五六日天]))?(.*)$/, function (_, y, m, d, w1, w2, rest) {
      var w = w1 || w2;
      var base = String(d).padStart(2, "0") + "/" + String(m).padStart(2, "0") + "/" + y;
      if (w) base += " (" + (WEEKDAY_SHORT[w] || w) + ")";
      return rest && rest.trim() ? base + " " + translateStr(rest.trim()) : base;
    }],
    [/^(\d{4})\s*年\s*(\d{1,2})\s*月$/, function (_, y, m) {
      var mn = MONTH_SHORT[Number(m)] || String(m).padStart(2, "0");
      return mn + "/" + y;
    }],
    [/^(\d{4})\s*年$/, "$1"],
    [/^(\d{1,2})\s*月\s*(\d{1,2})\s*日(?:\s*(.*))?$/, function (_, m, d, rest) {
      var base = String(d).padStart(2, "0") + "/" + String(m).padStart(2, "0");
      return rest ? base + " " + translateStr(rest) : base;
    }],
    [/^(\d{1,2})\s*月$/, function (_, m) {
      return MONTH_SHORT[Number(m)] || (m + "º mês");
    }],
    [/^(\d{1,2})\s*日$/, "$1"],
    [/^(今天|昨天|明天|前天|后天)\s+(.+)$/, function (_, day, rest) {
      var dm = { "今天": "Hoje", "昨天": "Ontem", "明天": "Amanhã", "前天": "Anteontem", "后天": "Depois de amanhã" };
      return (dm[day] || day) + " " + translateStr(rest);
    }],
    [/^(上午|下午|早上|中午|晚上|凌晨)\s*(\d{1,2}:\d{2}(?::\d{2})?)$/, function (_, p, t) {
      var pm = { "上午": "Manhã", "下午": "Tarde", "早上": "Manhã", "中午": "Meio-dia", "晚上": "Noite", "凌晨": "Madrugada" };
      return t + " (" + (pm[p] || p) + ")";
    }],
    [/^(\d{4}\/\d{2}\/\d{2}|\d{2}:\d{2}:\d{2})\s*同步$/, "Sincronizado em $1"],
    [/^(\d{1,2}:\d{2})\s*至\s*(\d{1,2}:\d{2})$/, "$1 até $2"],
    [/^(.+)\s*-\s*开始$/, "$1 - Início"],
    [/^结束\s*-\s*(.+)$/, "Término - $1"],
    [/^周([一二三四五六日天])$/, function (_, w) { return WEEKDAY_SHORT[w] || w; }],
    [/^星期([一二三四五六日天])$/, function (_, w) { return WEEKDAY_SHORT[w] || w; }],
    [/^\(周([一二三四五六日天])\)$/, function (_, w) { return "(" + (WEEKDAY_SHORT[w] || w) + ")"; }],
    [/^\((\d{1,2})日\)$/, "(dia $1)"],
    [/^第\s*(\d+)\s*周$/, "Sem. $1"],
    [/^第\s*(\d+)\s*页$/, "Página $1"],
    [/^第\s*(\d+)\s*个$/, "$1º"],

    // Relative times & durations
    [/^刚刚同步$/, "Sincronizado agora"],
    [/^(\d+)\s*分钟前同步$/, "Sincronizado há $1 min"],
    [/^(\d+)\s*小时前同步$/, "Sincronizado há $1 h"],
    [/^(\d+)\s*天前同步$/, "Sincronizado há $1 dia(s)"],
    [/^(\d+)\s*小时后过期$/, "Expira em $1h"],
    [/^(\d+)\s*分钟前$/, "Há $1 min"],
    [/^(\d+)\s*秒前$/, "Há $1 s"],
    [/^(\d+)\s*小时前$/, "Há $1h"],
    [/^(\d+)\s*天前$/, "Há $1 dias"],
    [/^(\d+)\s*天后$/, "Em $1 dias"],
    [/^(\d+)\s*周前$/, "Há $1 sem"],
    [/^(\d+)\s*小时$/, "$1 h"],
    [/^(\d+)\s*分钟$/, "$1 min"],
    [/^(\d+)\s*秒$/, "$1 s"],
    [/^(\d+)\s*天$/, "$1 dia(s)"],
    [/^(\d+)\s*周$/, "$1 sem"],
    [/^每(\d+)天$/, "A cada $1 dias"],
    [/^每(\d+)周$/, "A cada $1 semanas"],
    [/^每(\d+)月$/, "A cada $1 meses"],
    [/^每(\d+)年$/, "A cada $1 anos"],
    [/^(.+)的(\d+)岁生日$/, "Aniversário de $2 anos de $1"],
    [/^(\d+)周年-(.+)$/, "$2 ($1º aniversário)"],
    [/^将于\s*(.+?)\s*到期$/, "Expira em $1"],
    [/^将于\s*(.+?)\s*生效$/, "Entra em vigor em $1"],
    [/^(.+?)\s*将于\s*(.+?)\s*生效$/, "$1 entra em vigor em $2"],
    [/^(.+?)\s*将于\s*(.+?)\s*到期$/, "$1 expira em $2"],
    [/^已于\s*(.+?)\s*过期$/, "Expirou em $1"],

    // Counts & Labels
    [/^上次备份[：:]\s*(.*)$/, function (_, r) { return "Último backup: " + translateStr(r); }],
    [/^当前版本[：:]\s*(.*)$/, "Versão atual: $1"],
    [/^最新版本[：:]\s*(.*)$/, "Versão mais recente: $1"],
    [/^反馈码[：:]\s*(.*)$/, "Código de feedback: $1"],
    [/^说话人\s*(\d+)$/, "Falante $1"],
    [/^共\s*(\d+)\s*(张|个|条|项|篇|份|页|文件|图片|照片|视频|音频|笔记|待办|日程|录音)?$/, function (_, n, u) {
      var um = { "张": "imagem(ns)", "项": "item(ns)", "页": "página(s)", "文件": "arquivo(s)", "图片": "imagem(ns)", "照片": "foto(s)", "视频": "vídeo(s)", "音频": "áudio(s)", "笔记": "nota(s)", "待办": "tarefa(s)", "日程": "evento(s)", "录音": "gravação(ões)" };
      return "Total: " + n + (u && um[u] ? " " + um[u] : "");
    }],
    [/^已选(?:择)?\s*(\d+)\s*(?:张|个|条|项|篇|份)?$/, "$1 selecionado(s)"],
    [/^(\d+)\s*(?:个|张|条|项|篇|份)\s*(文件|项目|图片|照片|视频|音频|笔记|待办|日程|录音)$/, function (_, n, u) {
      var um = { "文件": "arquivo(s)", "项目": "item(ns)", "图片": "imagem(ns)", "照片": "foto(s)", "视频": "vídeo(s)", "音频": "áudio(s)", "笔记": "nota(s)", "待办": "tarefa(s)", "日程": "evento(s)", "录音": "gravação(ões)" };
      return n + " " + (um[u] || u);
    }],

    // Progress, Transfer, Backup, Recorder, Album dialogs
    [/^正在上传\s*(\d+)\s*个项目$/, "Enviando $1 item(ns)"],
    [/^正在下载\s*(\d+)\s*个项目$/, "Baixando $1 item(ns)"],
    [/^正在导入\s*(\d+)\/(\d+)\s*个项目至相册$/, "Importando $1/$2 item(ns) para o Álbum"],
    [/^已成功导入\s*(\d+)\s*项$/, "$1 item(ns) importado(s) com sucesso"],
    [/^已移动\s*(\d+)\s*项至“(.+)”$/, "$1 item(ns) movido(s) para \"$2\""],
    [/^已复制\s*(\d+)\s*项至“(.+)”$/, "$1 item(ns) copiado(s) para \"$2\""],
    [/^已成功保存到原子笔记“(.+)”$/, "Salvo com sucesso no Notas Origin \"$1\""],
    [/^正在备份\s*([\d.]+)%$/, "Fazendo backup $1%"],
    [/^正在恢复\s*([\d.]+)%$/, "Restaurando $1%"],
    [/^正在备份\s*(\d+)\/(\d+)\s*个$/, "Fazendo backup $1/$2"],
    [/^正在保存已备份信息\s*([\d.]+)%$/, "Salvando informações do backup $1%"],
    [/^已备份(\d+)个图片\/视频，还有(\d+)个未备份$/, "$1 fotos/vídeos com backup, $2 restantes"],
    [/^有(\d+)个图片\/视频未备份$/, "$1 foto(s)/vídeo(s) sem backup"],
    [/^已优化\s*(.+?)\s*空间$/, "$1 de espaço otimizado"],
    [/^已备份完成\s*(.+?)，预计还剩(.+?)。?$/, "Backup concluído: $1, tempo restante estimado: $2."],
    [/^已恢复完成\s*(.+?)，预计还剩(.+?)。?$/, "Restauração concluída: $1, tempo restante estimado: $2."],
    [/^成功备份\s*(.+?)，(\d+)\s*项失败，用时(.+?)，(.*)$/, "Backup de $1 concluído ($2 falha(s)), tempo: $3, $4"],
    [/^成功恢复\s*(.+?)，(\d+)\s*项失败，用时(.+?)，(.*)$/, "Restauração de $1 concluída ($2 falha(s)), tempo: $3, $4"],
    [/^“(.+)”\s*图片视频备份已暂停。?$/, "Backup de fotos e vídeos de \"$1\" pausado."],
    [/^“(.+)”的图片视频备份已暂停。?$/, "Backup de fotos e vídeos de \"$1\" pausado."],
    [/^“(.+)”数据备份(结束|成功|失败)$/, function (_, n, s) {
      var m = { "结束": "concluído", "成功": "bem-sucedido", "失败": "falhou" };
      return "Backup de dados de \"" + n + "\" " + (m[s] || s);
    }],
    [/^“(.+)”数据恢复(结束|成功|失败)$/, function (_, n, s) {
      var m = { "结束": "concluída", "成功": "bem-sucedida", "失败": "falhou" };
      return "Restauração de dados de \"" + n + "\" " + (m[s] || s);
    }],
    [/^正在转文本、文本整理\s*(\d+)%$/, "Transcrevendo e organizando texto $1%"],
    [/^正在转文本\s*(\d+)%$/, "Transcrevendo $1%"],
    [/^正在生成文本整理\s*(\d+)%$/, "Organizando texto $1%"],
    [/^正在文本整理(.*?)。?$/, "Organizando texto$1."],
    [/^正在转文本(.*?)。?$/, "Transcrevendo$1."],
    [/^，已存为“(.+)”$/, ", salvo como \"$1\""],
    [/^，(\d+)个备份失败$/, ", $1 falha(s) no backup"],
    [/^删除\s*(\d+)\s*个项目[？?]$/, "Excluir $1 item(ns)?"],
    [/^永久删除\s*(\d+)\s*个项目[？?]$/, "Excluir permanentemente $1 item(ns)?"],
    [/^永久删除\s*(\d+)\s*张连拍照片[？?]$/, "Excluir permanentemente $1 fotos em sequência?"],
    [/^删除\s*(\d+)\s*张连拍照片[？?]$/, "Excluir $1 fotos em sequência?"],
    [/^确定永久删除\s*(\d+)\s*个项目吗[？?]$/, "Excluir permanentemente $1 item(ns)?"],
    [/^确定从所有设备及云端删除\s*(\d+)\s*个项目吗[？?]$/, "Excluir $1 item(ns) de todos os dispositivos e da nuvem?"],
    [/^从电脑、云端及其他同步设备中(永久)?删除\s*(\d+)\s*个项目[？?]$/, function (_, perm, n) {
      return (perm ? "Excluir permanentemente " : "Excluir ") + n + " item(ns) do computador, da nuvem e de outros dispositivos sincronizados?";
    }],
    [/^从套件、云端及其他同步设备中永久删除\s*(\d+)\s*个项目[？?]$/, "Excluir permanentemente $1 item(ns) do Kit Office, da nuvem e de outros dispositivos sincronizados?"],
    [/^从电脑、云端及其他同步设备中(永久)?删除此(图片|视频)[？?]$/, function (_, perm, t) {
      return (perm ? "Excluir permanentemente " : "Excluir ") + (t === "视频" ? "este vídeo" : "esta imagem") + " do computador, da nuvem e de outros dispositivos sincronizados?";
    }],
    [/^从电脑、云端及其他同步设备中(永久)?删除全部项目[？?]$/, function (_, perm) {
      return (perm ? "Excluir permanentemente " : "Excluir ") + "todos os itens do computador, da nuvem e de outros dispositivos sincronizados?";
    }],
    [/^所选(.+?)将在“最近删除”保留(\d+)天。?$/, "Os itens selecionados ficarão em \"Excluídos recentemente\" por $2 dias."],
    [/^此(.+?)将在“最近删除”保留(\d+)天。?$/, "Este item ficará em \"Excluídos recentemente\" por $2 dias."],
    [/^新建相册\((\d+)\)$/, "Novo álbum ($1)"],
    [/^是否连接“(.+)”[？?]$/, "Conectar a \"$1\"?"],
    [/^“(.+)”暂时无法连接$/, "Não foi possível conectar a \"$1\" no momento"],
    [/^设备占线，(.+)已连接$/, "Dispositivo ocupado, $1 já está conectado"],
    [/^仅与(.+)协同$/, "Colaborar apenas com $1"],
    [/^权限：(.+?)\s*·\s*(.+)$/, "Permissão: $1 · $2"],
    [/^含有(.+)的笔记、待办$/, "Notas e tarefas contendo $1"],
    [/^含有(.+)的笔记$/, "Notas contendo $1"],
    [/^不能超过(\d+)字$/, "Máximo de $1 caracteres"],
    [/^一次最多只可同时上传(\d+)个文件进入[！!]?$/, "Máximo de $1 arquivos por envio!"],
    [/^CalDAV账号（(.+)）$/, "Conta CalDAV ($1)"],
    [/^钉钉日程（(.+)）$/, "Agenda DingTalk ($1)"],
    [/^飞书（(.+)）$/, "Lark/Feishu ($1)"],
    [/^自动备份(.+)照片$/, "Backup automático de fotos de $1"],
    [/^最多查看到\s*(\d{4})\s*年的日程$/, "Limite de visualização até o ano $1"],
    [/^农历每年\((.+)\)$/, "Anualmente no calendário lunar ($1)"],
    [/^伊斯兰历(\d+)年$/, "Ano islâmico $1"],
    [/^(\d+)\.\s*打开(?:vivo办公套件|vivo Kit Office)的同步开关$/, "$1. Ative a sincronização do vivo Kit Office"],
    [/^(\d+)\.\s*打开手机\/平板电脑各应用的同步开关，并升级到最新版本$/, "$1. Ative a sincronização dos apps no celular/tablet e atualize para a versão mais recente"],
    [/^支持选择(.+?)的应用、个人数据（如图片、联系人等）、系统设置等内容备份至电脑。?$/, function (_, dev) {
      var dm = { "手机": "do celular", "平板": "do tablet" };
      return "Permite selecionar apps, dados pessoais (fotos, contatos, etc.) e configurações " + (dm[dev] || ("de " + dev)) + " para backup no computador.";
    }],
    [/^(.+?)和电脑使用\s*USB\s*连接才可使用该功能$/, function (_, dev) {
      var dm = { "手机": "o celular", "平板": "o tablet" };
      return "Conecte " + (dm[dev] || dev) + " e o computador via cabo USB para usar este recurso";
    }]
  ];

  // Safe phrase-level replacements for mixed strings that didn't hit EXACT or PATTERNS
  var PHRASES = [
    ["vivo办公套件", "vivo Kit Office"],
    ["办公套件", "Kit Office"],
    ["量子套件", "vivo Kit Office"],
    ["原子笔记", "Notas Origin"],
    ["原子便签", "Notas Origin"],
    ["蓝心小V", "BlueLM XiaoV"],
    ["键鼠协同", "Colaboração de teclado e mouse"],
    ["设备互联", "Conexão entre dispositivos"],
    ["跨设备互联", "Conexão entre dispositivos"],
    ["手机投屏", "Espelhamento de tela"],
    ["镜像投屏", "Espelhamento de tela"],
    ["电脑模式", "Modo Área de trabalho"],
    ["屏幕扩展", "Extensão de tela"],
    ["超级剪贴板", "Super área de transferência"],
    ["文件传输", "Transferência de arquivos"],
    ["图片视频备份", "Backup de fotos e vídeos"],
    ["整机备份与恢复", "Backup e restauração completos"],
    ["最近删除", "Excluídos recentemente"],
    ["云连接", "Conexão em nuvem"],
    ["正在加载", "Carregando"],
    ["加载中", "Carregando"],
    ["正在同步", "Sincronizando"],
    ["同步中", "Sincronizando"],
    ["已同步", "Sincronizado"],
    ["未连接", "Desconectado"],
    ["已连接", "Conectado"],
    ["星期一", "Segunda"],
    ["星期二", "Terça"],
    ["星期三", "Quarta"],
    ["星期四", "Quinta"],
    ["星期五", "Sexta"],
    ["星期六", "Sábado"],
    ["星期日", "Domingo"],
    ["周一", "Seg"],
    ["周二", "Ter"],
    ["周三", "Qua"],
    ["周四", "Qui"],
    ["周五", "Sex"],
    ["周六", "Sáb"],
    ["周日", "Dom"],
    ["今天", "Hoje"],
    ["昨天", "Ontem"],
    ["明天", "Amanhã"],
    ["全天", "Dia inteiro"],
    ["无提醒", "Sem lembrete"],
    ["农历", "Lunar"],
    ["上午", "Manhã"],
    ["下午", "Tarde"],
    ["晚上", "Noite"],
    ["录音机", "Gravador"],
    ["日历", "Calendário"],
    ["相册", "Álbum"],
    ["待办", "Tarefas"],
    ["笔记", "Notas"],
    ["文档", "Documentos"]
  ];

  function translateStr(raw) {
    if (!raw || typeof raw !== "string" || !CJK_RE.test(raw)) return raw;
    var lead = raw.match(/^\s*/)[0];
    var trail = raw.match(/\s*$/)[0];
    var core = raw.trim();
    if (!core) return raw;

    // 1. Exact dictionary match
    if (Object.prototype.hasOwnProperty.call(EXACT, core)) {
      return lead + EXACT[core] + trail;
    }

    // 2. Dynamic regex rules
    for (var i = 0; i < PATTERNS.length; i++) {
      var rule = PATTERNS[i];
      if (rule[0].test(core)) {
        return lead + core.replace(rule[0], rule[1]) + trail;
      }
    }

    // 3. Inline date normalization + safe phrase replacements
    var out = core;
    if (/\d{4}年\d{1,2}月\d{1,2}日/.test(out)) {
      out = out.replace(/(\d{4})年(\d{1,2})月(\d{1,2})日/g, function (_, y, m, d) {
        return String(d).padStart(2, "0") + "/" + String(m).padStart(2, "0") + "/" + y;
      });
    }
    if (/\d{1,2}月\d{1,2}日/.test(out)) {
      out = out.replace(/(\d{1,2})月(\d{1,2})日/g, function (_, m, d) {
        return String(d).padStart(2, "0") + "/" + String(m).padStart(2, "0");
      });
    }
    if (out !== core && Object.prototype.hasOwnProperty.call(EXACT, out)) {
      return lead + EXACT[out] + trail;
    }
    if (CJK_RE.test(out) && out.length < 160) {
      for (var p = 0; p < PHRASES.length; p++) {
        if (out.indexOf(PHRASES[p][0]) !== -1) {
          out = out.split(PHRASES[p][0]).join(PHRASES[p][1]);
        }
      }
    }
    return lead + out + trail;
  }

  function isUserEditable(node) {
    var el = node.nodeType === 1 ? node : node.parentElement;
    while (el) {
      var tag = el.tagName;
      if (tag === "SCRIPT" || tag === "STYLE" || tag === "TEXTAREA" || tag === "CODE" || tag === "PRE") return true;
      if (el.isContentEditable) return true;
      var cls = el.className;
      if (typeof cls === "string" && (cls.indexOf("mce-content-body") !== -1 || cls.indexOf("ProseMirror") !== -1 || cls.indexOf("note-editor-content") !== -1)) {
        return true;
      }
      el = el.parentElement;
    }
    return false;
  }

  var ATTRS = ["placeholder", "title", "aria-label", "data-placeholder"];

  function processTextNode(node) {
    if (!node || node.nodeType !== 3) return;
    var val = node.nodeValue;
    if (!val || !CJK_RE.test(val)) return;
    if (isUserEditable(node)) return;
    if (val.trim() === "日") {
      var pe = node.parentElement;
      if (pe && pe.closest && pe.closest('th, [role="columnheader"], .month-header-weekly, .month-header, .fc-col-header-cell, .el-date-table, .week, .week-header, .calendar-week, .week-item')) {
        node.nodeValue = val.replace("日", "Dom");
        return;
      }
    }
    var next = translateStr(val);
    if (next !== val) {
      node.nodeValue = next;
    }
  }

  function processElement(el) {
    if (!el || el.nodeType !== 1) return;
    var tag = el.tagName;
    if (tag === "SCRIPT" || tag === "STYLE") return;
    if (tag === "INPUT" && el.readOnly && el.value && CJK_RE.test(el.value)) {
      var nextVal = translateStr(el.value);
      if (nextVal !== el.value) {
        el.value = nextVal;
      }
    }
    for (var i = 0; i < ATTRS.length; i++) {
      var a = ATTRS[i];
      if (el.hasAttribute(a)) {
        var av = el.getAttribute(a);
        if (av && CJK_RE.test(av)) {
          var nv = translateStr(av);
          if (nv !== av) el.setAttribute(a, nv);
        }
      }
    }
  }

  function walkSubtree(root) {
    if (!root || !isPtBrActive()) return;
    if (root.nodeType === 3) {
      processTextNode(root);
      return;
    }
    if (root.nodeType !== 1 && root.nodeType !== 9 && root.nodeType !== 11) return;
    if (root.nodeType === 1) {
      if (isUserEditable(root)) return;
      processElement(root);
    }
    var walker = document.createTreeWalker(root, 5, null, false);
    var cur;
    while ((cur = walker.nextNode())) {
      if (cur.nodeType === 3) {
        processTextNode(cur);
      } else if (cur.nodeType === 1) {
        processElement(cur);
      }
    }
  }

  var pendingNodes = new Set();
  var scheduled = false;

  function flush() {
    scheduled = false;
    if (!isPtBrActive()) {
      pendingNodes.clear();
      return;
    }
    if (document.title && CJK_RE.test(document.title)) {
      var nt = translateStr(document.title);
      if (nt !== document.title) document.title = nt;
    }
    pendingNodes.forEach(function (n) {
      walkSubtree(n);
    });
    pendingNodes.clear();
  }

  function schedule(node) {
    if (!node) return;
    pendingNodes.add(node);
    if (!scheduled) {
      scheduled = true;
      (window.requestAnimationFrame || setTimeout)(flush, 16);
    }
  }

  function startObserver() {
    if (!document.documentElement) {
      setTimeout(startObserver, 50);
      return;
    }
    walkSubtree(document.documentElement);
    if (document.title && CJK_RE.test(document.title)) {
      document.title = translateStr(document.title);
    }
    // Extra sweeps for async Vue chunks & ElementUI popovers
    setTimeout(function () { walkSubtree(document.documentElement); }, 400);
    setTimeout(function () { walkSubtree(document.documentElement); }, 1500);

    var obs = new MutationObserver(function (mutations) {
      if (!isPtBrActive()) return;
      for (var i = 0; i < mutations.length; i++) {
        var m = mutations[i];
        if (m.type === "characterData") {
          schedule(m.target);
        } else if (m.type === "attributes") {
          processElement(m.target);
        } else if (m.addedNodes && m.addedNodes.length) {
          for (var j = 0; j < m.addedNodes.length; j++) {
            schedule(m.addedNodes[j]);
          }
        }
      }
    });
    obs.observe(document.documentElement, {
      subtree: true,
      childList: true,
      characterData: true,
      attributes: true,
      attributeFilter: ATTRS
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", startObserver, { once: true });
  } else {
    startObserver();
  }
})();
