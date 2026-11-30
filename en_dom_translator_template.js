;(function () {
  if (typeof window === "undefined" || window.__VIVO_EN_DOM_INIT__) return;
  window.__VIVO_EN_DOM_INIT__ = true;

  var EXACT = __EXACT_DICT_JSON__;

  var WEEKDAY_SHORT = {
    "一": "Mon", "二": "Tue", "三": "Wed", "四": "Thu", "五": "Fri", "六": "Sat", "日": "Sun", "天": "Sun"
  };
  var WEEKDAY_LONG = {
    "一": "Monday", "二": "Tuesday", "三": "Wednesday", "四": "Thursday", "五": "Friday", "六": "Saturday", "日": "Sunday", "天": "Sunday"
  };
  var MONTH_SHORT = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

  function isEnUsActive() {
    try {
      if (window.__vivoCurrentLang) return window.__vivoCurrentLang === "en_US";
    } catch (e) {}
    return true;
  }

  var CJK_RE = /[\u4e00-\u9fff]/;

  var PATTERNS = [
    // Dates & Calendar headers
    [/^(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日(?:\s*星期([一二三四五六日天])|\s*周([一二三四五六日天]))?(.*)$/, function (_, y, m, d, w1, w2, rest) {
      var w = w1 || w2;
      var base = String(m).padStart(2, "0") + "/" + String(d).padStart(2, "0") + "/" + y;
      if (w) base += " (" + (WEEKDAY_SHORT[w] || w) + ")";
      return rest && rest.trim() ? base + " " + translateStr(rest.trim()) : base;
    }],
    [/^(\d{4})\s*年\s*(\d{1,2})\s*月$/, function (_, y, m) {
      var mn = MONTH_SHORT[Number(m)] || String(m).padStart(2, "0");
      return mn + "/" + y;
    }],
    [/^(\d{4})\s*年$/, "$1"],
    [/^(\d{1,2})\s*月\s*(\d{1,2})\s*日(?:\s*(.*))?$/, function (_, m, d, rest) {
      var base = String(m).padStart(2, "0") + "/" + String(d).padStart(2, "0");
      return rest ? base + " " + translateStr(rest) : base;
    }],
    [/^(\d{1,2})\s*月$/, function (_, m) {
      return MONTH_SHORT[Number(m)] || (m + "th month");
    }],
    [/^(\d{1,2})\s*日$/, "$1"],
    [/^(今天|昨天|明天|前天|后天)\s+(.+)$/, function (_, day, rest) {
      var dm = { "今天": "Today", "昨天": "Yesterday", "明天": "Tomorrow", "前天": "Day before yesterday", "后天": "Day after tomorrow" };
      return (dm[day] || day) + " " + translateStr(rest);
    }],
    [/^(上午|下午|早上|中午|晚上|凌晨)\s*(\d{1,2}:\d{2}(?::\d{2})?)$/, function (_, p, t) {
      var pm = { "上午": "AM", "下午": "PM", "早上": "Morning", "中午": "Noon", "晚上": "Evening", "凌晨": "Early morning" };
      return t + " (" + (pm[p] || p) + ")";
    }],
    [/^(\d{4}\/\d{2}\/\d{2}|\d{2}:\d{2}:\d{2})\s*同步$/, "Synced at $1"],
    [/^(\d{1,2}:\d{2})\s*至\s*(\d{1,2}:\d{2})$/, "$1 to $2"],
    [/^(.+)\s*-\s*开始$/, "$1 - Start"],
    [/^结束\s*-\s*(.+)$/, "End - $1"],
    [/^周([一二三四五六日天])$/, function (_, w) { return WEEKDAY_SHORT[w] || w; }],
    [/^星期([一二三四五六日天])$/, function (_, w) { return WEEKDAY_SHORT[w] || w; }],
    [/^\(周([一二三四五六日天])\)$/, function (_, w) { return "(" + (WEEKDAY_SHORT[w] || w) + ")"; }],
    [/^\((\d{1,2})日\)$/, "(Day $1)"],
    [/^第\s*(\d+)\s*周$/, "Week $1"],
    [/^第\s*(\d+)\s*页$/, "Page $1"],
    [/^第\s*(\d+)\s*个$/, "$1"],
    [/^(当天|今天|昨天|明天)\s*(\d{1,2}:\d{2}(?::\d{2})?)$/, function (_, d, t) {
      var dm = { "当天": "Same day", "今天": "Today", "昨天": "Yesterday", "明天": "Tomorrow" };
      return (dm[d] || d) + " " + t;
    }],
    [/^添加(.+?)类型$/, function (_, t) {
      var tm = { "日程": "event", "待办": "task", "任务": "task", "笔记": "note", "便签": "note", "清单": "list", "Tarefas": "task", "Tasks": "task", "Notes": "note", "Eventos": "event", "Event": "event" };
      return "Add " + (tm[t] || t) + " type";
    }],
    [/^共\s*(\d+)\s*个文件$/, "Total: $1 file(s)"],
    [/^为确保您能收到通知，请检查并打开电脑系统设置中的[“"]?(.+?)[”"]?通知。?$/, function (_, n) {
      return "To receive notifications, check and turn on notifications for \"" + n + "\" in your computer's system settings.";
    }],
    [/^搜索Kit Office、电脑和(.+?)设备的文件$/, function (_, dev) {
      var dm = { "Conectado": "connected", "conectado": "connected", "Connected": "connected", "conectados": "connected" };
      return "Search files on Kit Office, computer, and " + (dm[dev] || dev) + " devices";
    }],
    [/^开启电脑模式$/, "Turn on Desktop mode"],
    [/^加入\s*用户体验改进计划$/, "Join User Experience Improvement Program"],

    // Relative times & durations
    [/^刚刚同步$/, "Just synced"],
    [/^(\d+)\s*分钟前同步$/, "Synced $1 min ago"],
    [/^(\d+)\s*小时前同步$/, "Synced $1h ago"],
    [/^(\d+)\s*天前同步$/, "Synced $1 day(s) ago"],
    [/^(\d+)\s*小时后过期$/, "Expires in $1h"],
    [/^(\d+)\s*分钟前$/, "$1 min ago"],
    [/^(\d+)\s*秒前$/, "$1 s ago"],
    [/^(\d+)\s*小时前$/, "$1h ago"],
    [/^(\d+)\s*天前$/, "$1 day(s) ago"],
    [/^(\d+)\s*天后$/, "In $1 day(s)"],
    [/^(\d+)\s*周前$/, "$1 week(s) ago"],
    [/^(\d+)\s*小时$/, "$1 h"],
    [/^(\d+)\s*分钟$/, "$1 min"],
    [/^(\d+)\s*秒$/, "$1 s"],
    [/^(\d+)\s*天$/, "$1 day(s)"],
    [/^(\d+)\s*周$/, "$1 wk"],
    [/^每(\d+)天$/, "Every $1 days"],
    [/^每(\d+)周$/, "Every $1 weeks"],
    [/^每(\d+)月$/, "Every $1 months"],
    [/^每(\d+)年$/, "Every $1 years"],
    [/^(.+)的(\d+)岁生日$/, "$1's birthday ($2 years old)"],
    [/^(\d+)周年-(.+)$/, "$2 ($1-year anniversary)"],
    [/^将于\s*(.+?)\s*到期$/, "Expires on $1"],
    [/^将于\s*(.+?)\s*生效$/, "Effective on $1"],
    [/^(.+?)\s*将于\s*(.+?)\s*生效$/, "$1 takes effect on $2"],
    [/^(.+?)\s*将于\s*(.+?)\s*到期$/, "$1 expires on $2"],
    [/^已于\s*(.+?)\s*过期$/, "Expired on $1"],

    // Counts & Labels
    [/^上次备份[：:]\s*(.*)$/, function (_, r) { return "Last backup: " + translateStr(r); }],
    [/^当前版本[：:]\s*(.*)$/, "Current version: $1"],
    [/^最新版本[：:]\s*(.*)$/, "Latest version: $1"],
    [/^反馈码[：:]\s*(.*)$/, "Feedback code: $1"],
    [/^说话人\s*(\d+)$/, "Speaker $1"],
    [/^共\s*(\d+)\s*(张|个|条|项|篇|份|页|文件|图片|照片|视频|音频|笔记|待办|日程|录音)?$/, function (_, n, u) {
      var um = { "张": "image(s)", "项": "item(s)", "页": "page(s)", "文件": "file(s)", "图片": "image(s)", "照片": "photo(s)", "视频": "video(s)", "音频": "audio", "笔记": "note(s)", "待办": "task(s)", "日程": "event(s)", "录音": "recording(s)" };
      return "Total: " + n + (u && um[u] ? " " + um[u] : "");
    }],
    [/^已选(?:择)?\s*(\d+)\s*(?:张|个|条|项|篇|份)?$/, "$1 selected"],
    [/^(\d+)\s*(?:个|张|条|项|篇|份)\s*(文件|项目|图片|照片|视频|音频|笔记|待办|日程|录音)$/, function (_, n, u) {
      var um = { "文件": "file(s)", "项目": "item(s)", "图片": "image(s)", "照片": "photo(s)", "视频": "video(s)", "音频": "audio", "笔记": "note(s)", "待办": "task(s)", "日程": "event(s)", "录音": "recording(s)" };
      return n + " " + (um[u] || u);
    }],

    // Progress, Transfer, Backup, Recorder, Album dialogs
    [/^正在上传\s*(\d+)\s*个项目$/, "Uploading $1 item(s)"],
    [/^正在下载\s*(\d+)\s*个项目$/, "Downloading $1 item(s)"],
    [/^正在导入\s*(\d+)\/(\d+)\s*个项目至相册$/, "Importing $1/$2 item(s) to Album"],
    [/^已成功导入\s*(\d+)\s*项$/, "$1 item(s) imported successfully"],
    [/^已移动\s*(\d+)\s*项至“(.+)”$/, "$1 item(s) moved to \"$2\""],
    [/^已复制\s*(\d+)\s*项至“(.+)”$/, "$1 item(s) copied to \"$2\""],
    [/^已成功保存到原子笔记“(.+)”$/, "Saved successfully to Origin Notes \"$1\""],
    [/^正在备份\s*([\d.]+)%$/, "Backing up $1%"],
    [/^正在恢复\s*([\d.]+)%$/, "Restoring $1%"],
    [/^正在备份\s*(\d+)\/(\d+)\s*个$/, "Backing up $1/$2"],
    [/^正在保存已备份信息\s*([\d.]+)%$/, "Saving backup info $1%"],
    [/^已备份(\d+)个图片\/视频，还有(\d+)个未备份$/, "$1 photos/videos backed up, $2 remaining"],
    [/^有(\d+)个图片\/视频未备份$/, "$1 photo(s)/video(s) not backed up"],
    [/^已优化\s*(.+?)\s*空间$/, "$1 of space optimized"],
    [/^已备份完成\s*(.+?)，预计还剩(.+?)。?$/, "Backup complete: $1, estimated time remaining: $2."],
    [/^已恢复完成\s*(.+?)，预计还剩(.+?)。?$/, "Restore complete: $1, estimated time remaining: $2."],
    [/^成功备份\s*(.+?)，(\d+)\s*项失败，用时(.+?)，(.*)$/, "Backup of $1 complete ($2 failed), time: $3, $4"],
    [/^成功恢复\s*(.+?)，(\d+)\s*项失败，用时(.+?)，(.*)$/, "Restore of $1 complete ($2 failed), time: $3, $4"],
    [/^“(.+)”\s*图片视频备份已暂停。?$/, "Photo & video backup for \"$1\" paused."],
    [/^“(.+)”的图片视频备份已暂停。?$/, "Photo & video backup for \"$1\" paused."],
    [/^“(.+)”数据备份(结束|成功|失败)$/, function (_, n, s) {
      var m = { "结束": "complete", "成功": "succeeded", "失败": "failed" };
      return "Data backup of \"" + n + "\" " + (m[s] || s);
    }],
    [/^“(.+)”数据恢复(结束|成功|失败)$/, function (_, n, s) {
      var m = { "结束": "complete", "成功": "succeeded", "失败": "failed" };
      return "Data restore of \"" + n + "\" " + (m[s] || s);
    }],
    [/^正在转文本、文本整理\s*(\d+)%$/, "Transcribing and organizing text $1%"],
    [/^正在转文本\s*(\d+)%$/, "Transcribing $1%"],
    [/^正在生成文本整理\s*(\d+)%$/, "Organizing text $1%"],
    [/^正在文本整理(.*?)。?$/, "Organizing text$1."],
    [/^正在转文本(.*?)。?$/, "Transcribing$1."],
    [/^，已存为“(.+)”$/, ", saved as \"$1\""],
    [/^，(\d+)个备份失败$/, ", $1 backup(s) failed"],
    [/^删除\s*(\d+)\s*个项目[？?]$/, "Delete $1 item(s)?"],
    [/^永久删除\s*(\d+)\s*个项目[？?]$/, "Permanently delete $1 item(s)?"],
    [/^永久删除\s*(\d+)\s*张连拍照片[？?]$/, "Permanently delete $1 burst photos?"],
    [/^删除\s*(\d+)\s*张连拍照片[？?]$/, "Delete $1 burst photos?"],
    [/^确定永久删除\s*(\d+)\s*个项目吗[？?]$/, "Permanently delete $1 item(s)?"],
    [/^确定从所有设备及云端删除\s*(\d+)\s*个项目吗[？?]$/, "Delete $1 item(s) from all devices and the cloud?"],
    [/^从电脑、云端及其他同步设备中(永久)?删除\s*(\d+)\s*个项目[？?]$/, function (_, perm, n) {
      return (perm ? "Permanently delete " : "Delete ") + n + " item(s) from the computer, cloud, and other synced devices?";
    }],
    [/^从套件、云端及其他同步设备中永久删除\s*(\d+)\s*个项目[？?]$/, "Permanently delete $1 item(s) from vivo Office Kit, cloud, and other synced devices?"],
    [/^从电脑、云端及其他同步设备中(永久)?删除此(图片|视频)[？?]$/, function (_, perm, t) {
      return (perm ? "Permanently delete " : "Delete ") + (t === "视频" ? "this video" : "this image") + " from the computer, cloud, and other synced devices?";
    }],
    [/^从电脑、云端及其他同步设备中(永久)?删除全部项目[？?]$/, function (_, perm) {
      return (perm ? "Permanently delete " : "Delete ") + "all items from the computer, cloud, and other synced devices?";
    }],
    [/^所选(.+?)将在“最近删除”保留(\d+)天。?$/, "The selected items will be kept in \"Recently Deleted\" for $2 days."],
    [/^此(.+?)将在“最近删除”保留(\d+)天。?$/, "This item will be kept in \"Recently Deleted\" for $2 days."],
    [/^新建相册\((\d+)\)$/, "New album ($1)"],
    [/^是否连接“(.+)”[？?]$/, "Connect to \"$1\"?"],
    [/^“(.+)”暂时无法连接$/, "Can't connect to \"$1\" right now"],
    [/^设备占线，(.+)已连接$/, "Device busy, $1 already connected"],
    [/^仅与(.+)协同$/, "Collaborate only with $1"],
    [/^权限：(.+?)\s*·\s*(.+)$/, "Permission: $1 · $2"],
    [/^含有(.+)的笔记、待办$/, "Notes and tasks containing $1"],
    [/^含有(.+)的笔记$/, "Notes containing $1"],
    [/^不能超过(\d+)字$/, "Maximum $1 characters"],
    [/^一次最多只可同时上传(\d+)个文件进入[！!]?$/, "Upload at most $1 files at a time!"],
    [/^CalDAV账号（(.+)）$/, "CalDAV account ($1)"],
    [/^钉钉日程（(.+)）$/, "DingTalk calendar ($1)"],
    [/^飞书（(.+)）$/, "Lark/Feishu ($1)"],
    [/^自动备份(.+)照片$/, "Auto backup $1 photos"],
    [/^最多查看到\s*(\d{4})\s*年的日程$/, "View events up to year $1"],
    [/^农历每年\((.+)\)$/, "Every year on the lunar calendar ($1)"],
    [/^伊斯兰历(\d+)年$/, "Islamic year $1"],
    [/^(\d+)\.\s*打开(?:vivo办公套件|vivo Kit Office|vivo Office Kit)的同步开关$/, "$1. Turn on sync for vivo Office Kit"],
    [/^(\d+)\.\s*打开手机\/平板电脑各应用的同步开关，并升级到最新版本$/, "$1. Turn on sync for each app on your phone/tablet and update to the latest version"],
    [/^支持选择(.+?)的应用、个人数据（如图片、联系人等）、系统设置等内容备份至电脑。?$/, function (_, dev) {
      var dm = { "手机": "your phone", "平板": "your tablet" };
      return "Choose apps, personal data (such as photos and contacts), system settings, and other content from " + (dm[dev] || dev) + " to back up to your computer.";
    }],
    [/^(.+?)和电脑使用\s*USB\s*连接才可使用该功能$/, function (_, dev) {
      var dm = { "手机": "your phone", "平板": "your tablet" };
      return "Connect " + (dm[dev] || dev) + " to the computer with a USB cable to use this feature";
    }]
  ];

  // Safe phrase-level replacements for mixed strings that didn't hit EXACT or PATTERNS
  var PHRASES = [
    ["vivo办公套件", "vivo Office Kit"],
    ["办公套件", "Office Kit"],
    ["量子套件", "vivo Office Kit"],
    ["原子笔记", "Origin Notes"],
    ["原子便签", "Origin Notes"],
    ["蓝心小V", "BlueLM XiaoV"],
    ["键鼠协同", "Keyboard & mouse collaboration"],
    ["设备互联", "Cross-device connection"],
    ["跨设备互联", "Cross-device connection"],
    ["手机投屏", "Screen mirroring"],
    ["镜像投屏", "Screen mirroring"],
    ["电脑模式", "Desktop mode"],
    ["屏幕扩展", "Screen extension"],
    ["超级剪贴板", "Super clipboard"],
    ["文件传输", "File transfer"],
    ["图片视频备份", "Photo & video backup"],
    ["整机备份与恢复", "Full backup & restore"],
    ["最近删除", "Recently Deleted"],
    ["云连接", "Cloud connection"],
    ["正在加载", "Loading"],
    ["加载中", "Loading"],
    ["正在同步", "Syncing"],
    ["同步中", "Syncing"],
    ["已同步", "Synced"],
    ["未连接", "Disconnected"],
    ["已连接", "Connected"],
    ["星期一", "Monday"],
    ["星期二", "Tuesday"],
    ["星期三", "Wednesday"],
    ["星期四", "Thursday"],
    ["星期五", "Friday"],
    ["星期六", "Saturday"],
    ["星期日", "Sunday"],
    ["周一", "Mon"],
    ["周二", "Tue"],
    ["周三", "Wed"],
    ["周四", "Thu"],
    ["周五", "Fri"],
    ["周六", "Sat"],
    ["周日", "Sun"],
    ["今天", "Today"],
    ["昨天", "Yesterday"],
    ["明天", "Tomorrow"],
    ["全天", "All day"],
    ["无提醒", "No reminder"],
    ["农历", "Lunar"],
    ["上午", "AM"],
    ["下午", "PM"],
    ["晚上", "Evening"],
    ["录音机", "Recorder"],
    ["日历", "Calendar"],
    ["相册", "Album"],
    ["待办", "Tasks"],
    ["笔记", "Notes"],
    ["文档", "Documents"],
    ["类型", " type"],
    ["添加", "Add "],
    ["北京", "Beijing"],
    ["上海", "Shanghai"],
    ["广州", "Guangzhou"],
    ["深圳", "Shenzhen"],
    ["香港", "Hong Kong"],
    ["澳门", "Macau"],
    ["台北", "Taipei"],
    ["东京", "Tokyo"],
    ["首尔", "Seoul"],
    ["新加坡", "Singapore"],
    ["曼谷", "Bangkok"],
    ["雅加达", "Jakarta"],
    ["新德里", "New Delhi"],
    ["孟买", "Mumbai"],
    ["迪拜", "Dubai"],
    ["伦敦", "London"],
    ["巴黎", "Paris"],
    ["柏林", "Berlin"],
    ["莫斯科", "Moscow"],
    ["纽约", "New York"],
    ["洛杉矶", "Los Angeles"],
    ["芝加哥", "Chicago"],
    ["多伦多", "Toronto"],
    ["悉尼", "Sydney"],
    ["墨尔本", "Melbourne"],
    ["圣保罗", "São Paulo"],
    ["里约热内卢", "Rio de Janeiro"],
    ["布宜诺斯艾利斯", "Buenos Aires"]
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
        return String(m).padStart(2, "0") + "/" + String(d).padStart(2, "0") + "/" + y;
      });
    }
    if (/\d{1,2}月\d{1,2}日/.test(out)) {
      out = out.replace(/(\d{1,2})月(\d{1,2})日/g, function (_, m, d) {
        return String(m).padStart(2, "0") + "/" + String(d).padStart(2, "0");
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
        node.nodeValue = val.replace("日", "Sun");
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
    if (!root || !isEnUsActive()) return;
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
    if (!isEnUsActive()) {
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
      if (!isEnUsActive()) return;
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
