# -*- coding: utf-8 -*-
"""从 06-mvp/index.html + demo_result.json 生成 GitHub Pages 静态演示版（docs/index.html、docs/demo.html）。

用法（在项目根目录运行）：python -I docs/build_demo.py
生成物特性：
- 真实 v0.7 界面 + 内嵌演示数据（离线可用，演示模式 6 步全流程可点）
- 接管 /api/* 接口：演示数据/状态/设置返回本地模拟；Key 存浏览器 localStorage（自带 Key 模式）
- 「在线分析（简化版）」：浏览器直连 DeepSeek API（实测 CORS 允许），用 5 篇示例文献实时生成候选缺口
- 完整管线（上传/真实分析）提示本地运行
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
          '在线分析（真实模型·自带 Key）</button>'
          '<a href="prototype.html" style="color:#2f7d6d;margin-left:10px">旧版原型</a>'
          '<a href="positioning.html" style="color:#2f7d6d;margin-left:10px">产品定位图</a>'
          ' ｜ 上传与完整分析请本地运行</div>\n')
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
  function fail(msg){ return new Response(JSON.stringify({ok:false,error:{code:'static_demo',message:msg,recovery:'完整功能请克隆仓库本地运行（见 README）。'}}),{status:503,headers:{'Content-Type':'application/json'}}); }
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
    return Promise.resolve(fail('静态演示版：该功能需本地运行。'));
  };
})();
</script>
<script>
/* 在线分析（简化版）：浏览器直连 DeepSeek，Key 只存本机 localStorage */
(function(){
  var LS_KEY='gm_demo_key';
  function lsGet(){ try{ return localStorage.getItem(LS_KEY)||''; }catch(e){ return ''; } }
  function esc(s){ return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  var TYPE_LABEL={mechanism:'机制空白',method:'方法空白',context:'情境空白',conflict:'结论冲突',theory:'理论空白',practice:'实践空白'};
  window.openOnlineAnalysis = function(){
    if(!lsGet()){
      if(typeof toast==='function') toast('请先在「设置」填写你的 DeepSeek API Key（只保存在本浏览器）','warn');
      if(typeof openSettings==='function'){ openSettings(); }
      return;
    }
    var body = '<p style="margin:0 0 10px">用内置 5 篇示例文献调用 <b>DeepSeek</b> 做一次真实缺口分析'
      +'（<b>在线简化版</b>：非完整 6 步管线，仅供演示）。</p>'
      +'<label class="small muted" for="oaHint">领域提示（可选）</label>'
      +'<input class="input" id="oaHint" maxlength="80" placeholder="如：AI 与就业 / 数字经济" style="width:100%;margin:4px 0 10px">'
      +'<p class="tiny muted" style="margin:0">预计费用约 ¥0.02（5 篇标题/作者/年份/摘要 ≈ 1.5K tokens）。'
      +'仅发送示例文献信息，不发送任何个人数据；Key 只保存在你自己的浏览器，不会上传到任何服务器。</p>';
    openModal('在线分析（真实模型）', body,
      '<button class="btn" data-action="modal-close">取消</button>'
      +'<button class="btn primary" id="oaRunBtn">开始分析</button>');
    var b=document.getElementById('oaRunBtn');
    if(b) b.onclick=runOA;
  };
  function docsDigest(){
    var docs=(window.__STATIC_DEMO__&&window.__STATIC_DEMO__.documents)||[];
    return docs.map(function(d,i){
      return (i+1)+'. '+((d.title||d.file_name||'未命名'))+'（'+((d.authors||'作者未知'))+'，'+((d.year||'年份未知'))+'）摘要：'+((d.abstract||'（无摘要）'));
    }).join('\\n');
  }
  function runOA(){
    var btn=document.getElementById('oaRunBtn');
    if(btn){ btn.disabled=true; btn.textContent='分析中…（约 10–20 秒）'; }
    var hint=(document.getElementById('oaHint')||{}).value||'';
    var sys='你是研究缺口分析助手。基于给定的文献列表，找出 3–5 个值得研究的缺口。'
      +'只输出一个 JSON 对象，不要输出任何其他文字或代码块标记，格式：'
      +'{"gaps":[{"type":"mechanism|method|context|conflict|theory|practice","title":"缺口标题（一句中文）",'
      +'"argument":"为什么这是缺口（2–3 句，须引用文献编号如 [1][2]）","confidence":"高|中|低",'
      +'"evidence_ids":[文献编号数字],"suggested_direction":"建议的研究方向（一句）"}]}。'
      +'缺口类型含义：mechanism=机制/中介路径未检验；method=方法/数据局限；context=情境/人群/时间未覆盖；'
      +'conflict=文献间结论冲突；theory=理论框架空白；practice=实践/政策转化空白。'
      +'每条缺口 argument 须明确基于哪些文献得出了什么、缺了什么。';
    var usr='文献列表：\\n'+docsDigest()+'\\n\\n领域提示：'+(hint||'（无）')+'\\n\\n请按格式输出 JSON。';
    fetch('https://api.deepseek.com/chat/completions',{
      method:'POST',
      headers:{'Content-Type':'application/json','Authorization':'Bearer '+lsGet()},
      body:JSON.stringify({model:'deepseek-chat',messages:[{role:'system',content:sys},{role:'user',content:usr}],temperature:0.3,max_tokens:2000})
    }).then(function(r){
      return r.text().then(function(t){
        var d={}; try{ d=JSON.parse(t); }catch(e){}
        if(!r.ok){ var em=(d.error&&d.error.message)||('HTTP '+r.status); throw new Error('DeepSeek：'+em); }
        var c=d.choices&&d.choices[0]&&d.choices[0].message&&d.choices[0].message.content;
        var m=(c||'').match(/\\{[\\s\\S]*\\}/);
        if(!m) throw new Error('模型返回格式异常（未找到 JSON），请重试。');
        var parsed=JSON.parse(m[0]);
        if(!parsed.gaps||!parsed.gaps.length) throw new Error('模型未返回缺口（gaps 为空），请重试。');
        renderOA(parsed.gaps, hint);
      });
    }).catch(function(e){
      openModal('在线分析失败',
        '<div class="err-box"><b>'+esc(e.message||e)+'</b>'
        +'<p class="tiny muted" style="margin:6px 0 0">常见原因：Key 无效/过期（401）、余额不足（402）、网络不通。'
        +'可在「设置」更换 Key 后重试。</p></div>',
        '<button class="btn" data-action="modal-close">关闭</button>');
    });
  }
  function renderOA(gaps, hint){
    var rows=gaps.map(function(g){
      var ev=(g.evidence_ids||[]).map(function(n){
        var docs=(window.__STATIC_DEMO__&&window.__STATIC_DEMO__.documents)||[];
        var d=docs[n-1]; return d?('<i>'+esc(d.title||d.file_name)+'</i>'):('['+n+']');
      }).join('；');
      return '<div style="border:1px solid #dbe3ee;border-radius:10px;padding:10px 12px;margin:8px 0;background:#fff">'
        +'<div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><b>'+esc(g.title)+'</b>'
        +'<span style="background:#eef5ff;color:#1f5fa8;border-radius:6px;padding:1px 8px;font-size:12px">'+esc(TYPE_LABEL[g.type]||g.type)+'</span>'
        +'<span style="color:#6b7280;font-size:12px">置信：'+esc(g.confidence||'—')+'</span></div>'
        +'<p style="margin:6px 0;font-size:13px">'+esc(g.argument||'')+'</p>'
        +'<p style="margin:0;font-size:12px;color:#6b7280">依据：'+ev
        +(g.suggested_direction?' ｜ 建议方向：'+esc(g.suggested_direction):'')+'</p></div>';
    }).join('');
    openModal('在线分析结果（简化版·DeepSeek 实时生成）',
      '<p class="tiny muted" style="margin:0 0 4px">领域提示：'+(hint?esc(hint):'无')
      +' ｜ 由真实模型实时生成，非完整 6 步管线产物，仅供演示；完整分析请本地运行。</p>'+rows,
      '<button class="btn" data-action="modal-close">关闭</button>');
  }
})();
</script>
'''
marker = app.index("<script>")
app = app[:marker] + override + app[marker:]

out = os.path.join(ROOT, "docs", "index.html")
io.open(out, "w", encoding="utf-8").write(app)
io.open(os.path.join(ROOT, "docs", "demo.html"), "w", encoding="utf-8").write(app)
print("OK bytes=%d scripts=%d -> docs/index.html, docs/demo.html" % (
    len(app.encode("utf-8")), app.count("<script>")))
