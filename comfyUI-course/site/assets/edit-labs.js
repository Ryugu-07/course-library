/* Synthetic classroom fixtures. No model, network or upload. */
(() => {
  "use strict";
  const cases=[["12.18",0],["12.28",12],["12.28",0]];
  function judge(idx){
    const [date,drift]=cases[idx];
    return {date,drift,pass:date==="12.28" && drift<=2};
  }
  function forecast(gap,turn){
    const actual=[2,4,6,turn?5:8,turn?4:10,turn?4:12];
    const predicted=actual.map((v,i)=>i>=3&&i<3+gap?2*(i+1):v);
    return {actual,predicted,errors:actual.map((v,i)=>Math.abs(predicted[i]-v))};
  }
  function timing(skipped,base,cost){
    const a=base+30,b=base+30-skipped+cost*skipped;
    return {a,b,calls:30/(30-skipped),speed:a/b,saved:(1-b/a)*100};
  }
  if(typeof module==="object" && module.exports){ module.exports={judge,forecast,timing};return; }
  function slider(id,title,lo,hi,step,v){
    return '<label>'+title+' <output for="'+id+'"></output><input id="'+id+'" type="range" min="'+lo+'" max="'+hi+'" value="'+v+'" step="'+step+'"></label>';
  }
  function poster(isEdit,idx){
    const p=judge(isEdit?idx:0);
    return '<svg aria-hidden="true" viewBox="0 0 480 308" class="'+(isEdit?'proposal':'original')+'">'+
      '<rect width="480" height="308" fill="#102939"/><circle cx="336" cy="140" r="95" fill="#f29c64"/>'+
      '<path d="M0 192Q95 107 214 157T480 125V308H0Z" fill="#39686a"/>'+
      '<path d="M0 229Q90 142 231 203T480 167V308H0Z" fill="#173b46"/>'+
      '<path d="M26 30h248 M26 280h425" stroke="#a2ccc1"/>'+
      '<g fill="#fff5d7" font-family="serif"><text x="26" y="65" font-size="16" letter-spacing="3">WINTER  /  07</text>'+
      '<text x="22" y="126" font-size="54">冬日潮汐</text><text x="26" y="256" font-size="18" letter-spacing="3">海岸美术馆</text>'+
      '<text x="307" y="259" font-size="52" font-family="monospace">'+p.date+'</text></g>'+
      '<g fill="none" stroke="#fff5d7" stroke-width="3" transform="translate('+(430-p.drift)+' 42)"><circle r="17"/><path d="M-21 0H21M0-21V21"/></g></svg>';
  }
  document.querySelectorAll("[data-edit-lab]").forEach(root=>{
    const type=root.dataset.editLab;
    const $=q=>root.querySelector(q);
    const n=q=>Number($('#'+q).value);
    const controls={
      poster:'<label>选择候选稿 <select id="choice"><option value="0">甲</option><option value="1" selected>乙</option><option value="2">丙</option></select></label>',
      forecast:'<label>真实轨迹 <select id="bend"><option value="1">突然转弯</option><option value="0">保持匀速</option></select></label>'+slider("gap","连续外推点数",0,2,1,2),
      timing:slider("skip","30 次中用预测代替的次数",0,20,1,10)+slider("base","固定开销（秒）",0,80,1,10)+slider("cost","每次预测耗时（秒）",0,1.2,.1,.1)
    };
    root.innerHTML='<form>'+controls[type]+'<div class="ed-picture" aria-hidden="true"></div>'+
      (type==="poster" ? slider("split","左侧原稿占比（%）",0,100,1,50)+'<details><summary>对照测量结果</summary><p role="status"></p></details>' : '<p role="status"></p>')+
      '<button type="reset">恢复题设</button></form>';
    const graph=$(".ed-picture"),status=$('[role=status]');
    function render(){
      root.querySelectorAll('output').forEach(o=>o.textContent=$("#"+o.getAttribute("for")).value);
      if(type==="poster"){
        const r=judge(n('choice'));
        graph.innerHTML='<div class="ed-poster">'+poster(false,0)+poster(true,n("choice"))+'<i></i></div>';
        graph.style.setProperty("--split",n("split")+"%");
        status.textContent="候选日期 "+r.date+"，标志中心移动 "+r.drift+" 像素。"+(r.pass?"两项通过。":r.drift?"日期正确，标志超出 2 像素的容差。":"标志没动，日期仍旧错误。")+" 画布为 480 × 308 的示意稿，左侧为原图，右侧为候选。";
      }else if(type==="forecast"){
        const {actual,predicted,errors}=forecast(n("gap"),n("bend"));
        const x=i=>25+82*i,y=a=>192-13*a;
        const curve=(values,color,dash)=>'<polyline points="'+values.map((a,i)=>x(i)+","+y(a)).join(' ')+'" fill="none" stroke="'+color+'" stroke-width="3" stroke-dasharray="'+dash+'"/>';
        graph.innerHTML='<svg viewBox="0 0 460 226"><path d="M16 15V190H450" stroke="var(--fg-soft)" fill="none"/>'+curve(actual,"var(--accent)","none")+curve(predicted,"var(--link)","5 6")+
          actual.map((a,i)=>'<circle cx="'+x(i)+'" cy="'+y(a)+'" r="4" fill="var(--accent)"/><text x="'+x(i)+'" y="211" style="fill:var(--fg);font-size:14px" text-anchor="middle">'+((i>=3&&i<3+n('gap'))?"预测":"实算")+'</text>').join('')+'</svg>实线与圆点为真实值，虚线为采用的值。';
        status.textContent="真实值 "+actual.join("、")+"。采用 "+predicted.join("、")+"。最大绝对误差 "+Math.max(...errors)+"。切回实算时，图中直接读回原曲线。";
      }else{
        const k=n('skip'),base=n('base'),cost=n('cost'),t=timing(k,base,cost);
        const bar=(title,real,estimate,total)=>'<div>'+title+' · '+total.toFixed(1)+' 秒</div><div class="ed-stack">'+[base,real,estimate].map(v=>'<i style="width:'+100*v/Math.max(t.a,t.b)+'%"></i>').join('')+'</div>';
        graph.innerHTML=bar("全部实算",30,0,t.a)+bar("带预测",30-k,k*cost,t.b)+'条带从左至右为固定开销、完整求值、预测。';
        status.textContent="实际求值 "+(30-k)+" 次，预测 "+k+" 次。调用数比 "+t.calls.toFixed(2)+"，端到端速度比 "+t.speed.toFixed(2)+"。等待时间"+(t.saved<0?"增加 ":"减少 ")+Math.abs(t.saved).toFixed(1)+"%。";
      }
    }
    $("form").addEventListener("input",render);
    $("form").addEventListener("reset",()=>queueMicrotask(render));
    render();
  });
})();
