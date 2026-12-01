# -*- coding: utf-8 -*-
"""从 06-mvp/index.html + demo_result.json 生成 GitHub Pages 静态演示版（docs/index.html、docs/demo.html）。

用法（在项目根目录运行）：python -I docs/build_demo.py
生成物特性：
- 真实 v0.7 界面 + 内嵌演示数据（离线可用，演示模式 6 步全流程可点）
- 接管 /api/* 接口：演示数据/状态/设置返回本地模拟；Key 存浏览器 localStorage（自带 Key 模式）
- 「在线分析（真实模型）」：浏览器直连 DeepSeek API（实测 CORS 允许）。
  两种入口：①顶部横幅按钮（内置 5 篇示例 / 上传 PDF ≤5 篇）②步骤 1「开始解析」直接走同一套
  浏览器内 pdf.js 解析 → DeepSeek 分析
- 主脚本补丁：IIFE 结束前暴露 openModal/toast/openSettings 为全局；startParse 在静态演示版走在线分析
- 完整管线（本地 6 步全流程）提示本地运行
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app = io.open(os.path.join(ROOT, "06-mvp", "index.html"), encoding="utf-8").read()
demo_js = json.dumps(
    json.load(io.open(os.path.join(ROOT, "06-mvp", "demo_result.json"), encoding="utf-8")),
    ensure_ascii=False,
).replace("</", "<" + chr(92) + "/")

banner = ('<div style="background:#eef5ff;border-bottom:1px solid #cfe0f5;color:#1f5fa8;'
          'padding:8px 16px;font-size:13px;text-align:center">'
          '静态演示版（GitHub Pages）——真实界面 + 内置 5 篇示例数据；点侧栏「演示数据」体验完整 6 步流程。'
          '<button onclick="window.openOnlineAnalysis()" style="margin:0 0 0 10px;padding:3px 12px;'
          'border:1px solid #1f5fa8;border-radius:8px;background:#fff;color:#1f5fa8;cursor:pointer;font-size:12px">'
          '在线分析（真实模型·可上传 PDF）</button>'
          '<a href="prototype.html" style="color:#2f7d6d;margin-left:10px">旧版原型</a>'
          '<a href="positioning.html" style="color:#2f7d6d;margin-left:10px">产品定位图</a>'
          ' ｜ 完整 6 步管线请本地运行</div>\n')
app = app.replace("<body>", "<body>\n" + banner, 1)

override = '''<script>
var __STATIC_DEMO__ = ''' + demo_js + ''';
</script>
<script>
/* 静态演示版：接管本应用 /api/* 接口；真实模型调用走 DeepSeek 直连 */
(function(){
  var DEMO = window.__STATIC_DEMO__;
  var realFetch = window.fetch.bind(window);
  function ok(obj){ return new Response(JSON.stringify(obj),{status:200,headers:{'Content-Type':'application/json'}}); }
  function fail(msg){ return new Response(JSON.stringify({ok:false,error:{code:'static_demo',message:msg,recovery:'在线分析请点顶部横幅「在线分析（真实模型）」或直接在步骤 1 点「开始解析」；完整 6 步管线请克隆仓库本地运行（见 README）。'}}),{status:503,headers:{'Content-Type':'application/json'}}); }
  var PRICES={input_per_m:2.0,output_per_m:8.0};
  var LS_KEY='gm_demo_key';
  function lsGet(){ try{ return localStorage.getItem(LS_KEY)||''; }catch(e){ return ''; } }
  function mask(k){ k=k||''; return k.length>7 ? k.slice(0,3)+'****'+k.slice(-4) : (k?'****':''); }
  window.fetch = function(url, opts){
    var p = String(url||'').split('?')[0];
    if(p.slice(0,5) !== '/api/') return realFetch(url, opts);
    if(p === '/api/demo_result') return Promise.resolve(ok({ok:true, result: DEMO}));
    if(p === '/api/status') return Promise.resolve(ok({ok:true, has_key:!!lsGet(), key_status:lsGet()?'local':'none', key_mask:mask(lsGet()), budget:10, privacy_accepted:true, prices:PRICES, model:'deepseek-chat', demo_available:true, active:false, progress:null, last_run:null, app_version:'0.5.0'}));
    if(p === '/api/projects') return Promise.resolve(ok({ok:true, projects:[], active_id:null}));
    if(p === '/api/errors') return Promise.resolve(ok({ok:true, errors:[]}));
    if(p === '/api/settings'){
      if(!opts || (opts.method||'GET') === 'GET'){
        return Promise.resolve(ok({ok:true, has_key:!!lsGet(), key_status:lsGet()?'local':'none', key_mask:mask(lsGet()), budget:10, privacy_accepted:true, prices:PRICES}));
      }
      try{
        var body = JSON.parse(opts.body||'{}');
        if(body.clear_key === true){ try{ localStorage.removeItem(LS_KEY); }catch(e){} }
        if(typeof body.key === 'string' && body.key.trim()){ try{ localStorage.setItem(LS_KEY, body.key.trim()); }catch(e){} }
        return Promise.resolve(ok({ok:true, has_key:!!lsGet(), key_status:lsGet()?'local':'none', key_mask:mask(lsGet()), budget:10, privacy_accepted:true, prices:PRICES}));
      }catch(e){ return Promise.resolve(fail('设置保存失败。')); }
    }
    if(p === '/api/doc_page') return Promise.resolve(ok({ok:true, text:'（静态演示版不含原文页面，请本地运行查看。）', page:1, pages:1}));
    if(p === '/api/upload') return Promise.resolve(fail('静态演示版不支持本地上传流程；在线分析请在步骤 1 选好文件后直接点「开始解析」，或在顶部横幅按钮里上传 PDF。'));
    return Promise.resolve(fail('静态演示版：该功能需本地运行。'));
  };
})();
</script>
<script>
/* 在线分析（简化版）：浏览器直连 DeepSeek；支持上传 PDF 浏览器内解析（pdf.js） */
(function(){
  var LS_KEY='gm_demo_key';
  var PDFJS_URL='https://cdn.jsdelivr.net/npm/pdfjs-dist@3.11.174/build/pdf.min.js';
  var PDFJS_WORKER='https://cdn.jsdelivr.net/npm/pdfjs-dist@3.11.174/build/pdf.worker.min.js';
  function lsGet(){ try{ return localStorage.getItem(LS_KEY)||''; }catch(e){ return ''; } }
  function esc(s){ return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  var TYPE_LABEL={mechanism:'机制空白',method:'方法空白',context:'情境空白',conflict:'结论冲突',theory:'理论空白',practice:'实践空白'};
  function loadScript(src){ return new Promise(function(res,rej){ var s=document.createElement('script'); s.src=src; s.onload=res; s.onerror=function(){ rej(new Error('解析库加载失败（网络问题），请重试。')); }; document.head.appendChild(s); }); }
  function pdfjsReady(){
    if(window.pdfjsLib) return Promise.resolve();
    return loadScript(PDFJS_URL).then(function(){ window.pdfjsLib.GlobalWorkerOptions.workerSrc=PDFJS_WORKER; });
  }
  function needKey(){
    if(lsGet()) return true;
    if(typeof toast==='function') toast('请先在「设置」填写你的 DeepSeek API Key（只保存在本浏览器）','warn');
    if(typeof openSettings==='function') openSettings();
    return false;
  }
  function openBusy(){
    openModal('在线分析进行中',
      '<div class="busy-box"><div class="spinner"></div><p>正在浏览器内解析 PDF 并调用 DeepSeek…</p><p class="tiny muted">约 10–30 秒，请勿关闭页面。</p></div>',
      '<button class="btn ghost" data-action="modal-close">后台运行</button>');
  }
  function renderOAFail(e){
    openModal('在线分析失败',
      '<div class="err-box"><b>'+esc(e.message||e)+'</b>'
      +'<p class="tiny muted" style="margin:6px 0 0">常见原因：Key 无效/过期（401）、余额不足（402）、网络不通、'
      +'PDF 为扫描版（提取不到文本）。可在「设置」更换 Key 后重试。</p></div>',
      '<button class="btn" data-action="modal-close">关闭</button>');
  }
  function renderOA(gaps, hint, metaNote){
    var rows=gaps.map(function(g){
      var ev=(g.evidence_ids||[]).map(function(n){ return '['+n+']'; }).join('、');
      return '<div style="border:1px solid #dbe3ee;border-radius:10px;padding:10px 12px;margin:8px 0;background:#fff">'
        +'<div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><b>'+esc(g.title)+'</b>'
        +'<span style="background:#eef5ff;color:#1f5fa8;border-radius:6px;padding:1px 8px;font-size:12px">'+esc(TYPE_LABEL[g.type]||g.type)+'</span>'
        +'<span style="color:#6b7280;font-size:12px">置信：'+esc(g.confidence||'—')+'</span></div>'
        +'<p style="margin:6px 0;font-size:13px">'+esc(g.argument||'')+'</p>'
        +'<p style="margin:0;font-size:12px;color:#6b7280">依据文献：'+ev
        +(g.suggested_direction?' ｜ 建议方向：'+esc(g.suggested_direction):'')+'</p></div>';
    }).join('');
    openModal('在线分析结果（简化版·DeepSeek 实时生成）',
      '<p class="tiny muted" style="margin:0 0 4px">分析对象：'+esc(metaNote||'')
      +' ｜ 领域提示：'+(hint?esc(hint):'无')
      +' ｜ 由真实模型实时生成，非完整 6 步管线产物，仅供演示；完整分析请本地运行。</p>'+rows,
      '<button class="btn" data-action="modal-close">关闭</button>');
  }
  function callLLM(digest, hint){
    var sys='你是研究缺口分析助手。基于给定的文献（标题+摘要或提取文本），找出 3–5 个值得研究的缺口。'
      +'只输出一个 JSON 对象，不要输出任何其他文字或代码块标记，格式：'
      +'{"gaps":[{"type":"mechanism|method|context|conflict|theory|practice","title":"缺口标题（一句中文）",'
      +'"argument":"为什么这是缺口（2–3 句，须引用文献编号如 [1][2]）","confidence":"高|中|低",'
      +'"evidence_ids":[文献编号数字],"suggested_direction":"建议的研究方向（一句）"}]}。'
      +'缺口类型含义：mechanism=机制/中介路径未检验；method=方法/数据局限；context=情境/人群/时间未覆盖；'
      +'conflict=文献间结论冲突；theory=理论框架空白；practice=实践/政策转化空白。'
      +'每条缺口 argument 须明确基于哪些文献得出了什么、缺了什么。';
    var usr='文献列表：\\n'+digest+'\\n\\n领域提示：'+(hint||'（无）')+'\\n\\n请按格式输出 JSON。';
    return fetch('https://api.deepseek.com/chat/completions',{
      method:'POST',
      headers:{'Content-Type':'application/json','Authorization':'Bearer '+lsGet()},
      body:JSON.stringify({model:'deepseek-chat',messages:[{role:'system',content:sys},{role:'user',content:usr}],temperature:0.3,max_tokens:2000})
    }).then(function(r){
      return r.text().then(function(t){
        var d={}; try{ d=JSON.parse(t); }catch(e){}
        if(!r.ok){ var em=(d.error&&d.error.message)||('HTTP '+r.status); throw new Error('DeepSeek：'+em); }
        var c=d.choices&&d.choices[0]&&d.choices[0].message&&d.choices[0].message.content;
        var mm=(c||'').match(/\\{[\\s\\S]*\\}/);
        if(!mm) throw new Error('模型返回格式异常（未找到 JSON），请重试。');
        var parsed=JSON.parse(mm[0]);
        if(!parsed.gaps||!parsed.gaps.length) throw new Error('模型未返回缺口（gaps 为空），请重试。');
        return parsed;
      });
    });
  }
  function builtinDigest(){
    var docs=(window.__STATIC_DEMO__&&window.__STATIC_DEMO__.documents)||[];
    return docs.map(function(d,i){
      return (i+1)+'. '+((d.title||d.file_name||'未命名'))+'（'+((d.authors||'作者未知'))+'，'+((d.year||'年份未知'))+'）摘要：'+((d.abstract||'（无摘要）'));
    }).join('\\n');
  }
  function extractPdf(file){
    return pdfjsReady().then(function(){
      return new Promise(function(res,rej){
        var fr=new FileReader();
        fr.onload=function(){
          window.pdfjsLib.getDocument({data:fr.result}).promise.then(function(pdf){
            var text=''; var pageNo=0;
            function next(){
              pageNo++;
              if(pageNo>pdf.numPages){ res(text); return; }
              pdf.getPage(pageNo).then(function(page){
                return page.getTextContent();
              }).then(function(tc){
                var parts=[];
                for(var i=0;i<tc.items.length;i++){ if(tc.items[i].str) parts.push(tc.items[i].str); }
                text+=parts.join(' ')+'\\n';
                if(text.length>9000){ text=text.slice(0,9000)+'\\n…（文本过长已截断）'; res(text); return; }
                next();
              }).catch(rej);
            }
            next();
          }).catch(rej);
        };
        fr.onerror=function(){ rej(new Error('文件读取失败。')); };
        fr.readAsArrayBuffer(file);
      });
    });
  }
  function validateFiles(files){
    if(!files.length) return '没有可分析的 PDF 文件。';
    if(files.length>5) return '在线分析一次最多 5 篇，请减少文件（完整管线请本地运行）。';
    for(var i=0;i<files.length;i++){
      if(files[i].size>10*1024*1024) return '《'+files[i].name+'》超过 10MB，请更换。';
    }
    return null;
  }
  function analyzeFiles(files, hint, metaNote){
    var bad=validateFiles(files);
    if(bad){ if(typeof toast==='function') toast(bad,'warn'); return; }
    openBusy();
    var jobs=files.map(function(f){ return extractPdf(f).then(function(t){ return {title:f.name, text:t}; }); });
    Promise.all(jobs).then(function(results){
      var empty=results.filter(function(r){ return (r.text||'').replace(/\\s/g,'').length<50; });
      if(empty.length===results.length){ throw new Error('未能从 PDF 提取到文本（可能是扫描版），请换用带文本层的 PDF。'); }
      var digest=results.map(function(r,i){
        var note=(r.text||'').replace(/\\s/g,'').length<50?'（未提取到文本）':'';
        return (i+1)+'. '+r.title+'\\n提取文本：'+(r.text||'')+note;
      }).join('\\n');
      if(digest.length>30000) digest=digest.slice(0,30000)+'\\n…（文本过长已截断）';
      return callLLM(digest, hint);
    }).then(function(parsed){
      renderOA(parsed.gaps, hint, metaNote||('上传 PDF '+files.length+' 篇'));
    }).catch(renderOAFail);
  }
  /* 入口 2：步骤 1「开始解析」按钮（静态演示版）直接走在线分析 */
  window.__oaAnalyzeFiles = function(files, hint){
    if(!needKey()) return;
    analyzeFiles(files||[], hint||'', '上传 PDF '+(files||[]).length+' 篇（步骤 1 入口）');
  };
  /* 入口 1：顶部横幅按钮 */
  window.openOnlineAnalysis = function(){
    if(!needKey()) return;
    var body = '<p style="margin:0 0 10px">用 <b>DeepSeek</b> 做一次真实缺口分析（<b>在线简化版</b>：非完整 6 步管线，仅供演示）。</p>'
      +'<label class="small muted">分析对象</label>'
      +'<div style="margin:4px 0 10px">'
      +'<label style="margin-right:14px"><input type="radio" name="oaMode" value="builtin" checked> 内置 5 篇示例文献</label>'
      +'<label><input type="radio" name="oaMode" value="upload"> 上传我的 PDF（≤5 篇，每篇 ≤10MB）</label>'
      +'</div>'
      +'<input class="input" id="oaFiles" type="file" accept="application/pdf,.pdf" multiple style="display:none;width:100%;margin:0 0 10px">'
      +'<label class="small muted" for="oaHint">领域提示（可选）</label>'
      +'<input class="input" id="oaHint" maxlength="80" placeholder="如：AI 与就业 / 数字经济" style="width:100%;margin:4px 0 10px">'
      +'<p class="tiny muted" style="margin:0" id="oaNote">预计费用约 ¥0.02（内置 5 篇摘要 ≈ 1.5K tokens）。'
      +'上传模式在浏览器内解析 PDF 文本后发送（约 ¥0.1–0.5/次，取决于文本量），PDF 与文本不经过任何第三方服务器，只发给 DeepSeek 做分析。'
      +'Key 只保存在你自己的浏览器。</p>';
    openModal('在线分析（真实模型）', body,
      '<button class="btn" data-action="modal-close">取消</button>'
      +'<button class="btn primary" id="oaRunBtn">开始分析</button>');
    var modes=document.getElementsByName('oaMode');
    for(var i=0;i<modes.length;i++){ modes[i].onchange=onModeChange; }
    var b=document.getElementById('oaRunBtn');
    if(b) b.onclick=runOA;
  };
  function onModeChange(){
    var m=document.querySelector('input[name="oaMode"]:checked');
    var f=document.getElementById('oaFiles'); var n=document.getElementById('oaNote');
    if(!m) return;
    if(m.value==='upload'){
      f.style.display='block';
      n.innerHTML='上传模式：PDF 在<b>你的浏览器内</b>解析（pdf.js，不经过任何服务器），提取文本后只发送给 DeepSeek 做分析。'
        +'预计费用约 ¥0.1–0.5/次（按文本量计费）；扫描版 PDF 可能提取不到文本。Key 只保存在你自己的浏览器。';
    } else {
      f.style.display='none';
      n.innerHTML='预计费用约 ¥0.02（内置 5 篇摘要 ≈ 1.5K tokens）。仅发送示例文献信息，不发送任何个人数据；Key 只保存在你自己的浏览器。';
    }
  }
  function runOA(){
    var m=document.querySelector('input[name="oaMode"]:checked');
    var mode=(m&&m.value)||'builtin';
    var hint=(document.getElementById('oaHint')||{}).value||'';
    if(mode==='upload'){
      var inp=document.getElementById('oaFiles');
      var files=(inp&&inp.files)?Array.prototype.slice.call(inp.files):[];
      var bad=validateFiles(files);
      if(bad){ if(typeof toast==='function') toast(bad,'warn'); return; }
      var btn=document.getElementById('oaRunBtn');
      if(btn){ btn.disabled=true; btn.textContent='浏览器内解析 PDF…'; }
      analyzeFiles(files, hint, '上传 PDF '+files.length+' 篇');
      return;
    }
    var b2=document.getElementById('oaRunBtn');
    if(b2){ b2.disabled=true; b2.textContent='分析中…（约 10–20 秒）'; }
    callLLM(builtinDigest(), hint).then(function(parsed){
      renderOA(parsed.gaps, hint, '内置 5 篇示例文献');
    }).catch(renderOAFail);
  }
})();
</script>
'''
# 主脚本补丁 1：IIFE 结束前把弹窗/提示/设置函数暴露为全局，供在线分析模块调用
assert app.count("loadStatus();\n})();") == 1, "main IIFE 结尾锚点未命中"
app = app.replace("loadStatus();\n})();",
                  "loadStatus();\nwindow.openModal=openModal;window.toast=toast;window.openSettings=openSettings;\n})();")
# 主脚本补丁 2：静态演示版里「开始解析」直接走浏览器内 pdf.js + 直连 DeepSeek
assert app.count("function startParse(){\n  if(state.busy) return;") == 1, "startParse 锚点未命中"
app = app.replace(
    "function startParse(){\n  if(state.busy) return;",
    "function startParse(){\n"
    "  if(window.__STATIC_DEMO__){\n"
    "    var pf=state.files.filter(function(f){return f.status==='pending'&&f.file;});\n"
    "    if(!pf.length) return toast('请先选择 PDF','warn');\n"
    "    return window.__oaAnalyzeFiles(pf.map(function(f){return f.file;}), state.domainHint||'');\n"
    "  }\n"
    "  if(state.busy) return;")

marker = app.index("<script>")
app = app[:marker] + override + app[marker:]

out = os.path.join(ROOT, "docs", "index.html")
io.open(out, "w", encoding="utf-8").write(app)
io.open(os.path.join(ROOT, "docs", "demo.html"), "w", encoding="utf-8").write(app)
print("OK bytes=%d scripts=%d -> docs/index.html, docs/demo.html" % (
    len(app.encode("utf-8")), app.count("<script>")))
