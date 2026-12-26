// Three different local pictures. Each static fallback remains readable without JS.
(function () {
  "use strict";
  const examples = {
    zero: {
      label: "零点实部 β（假设值）", min: 30, max: 80, start: 50, step: 5,
      describe: b => "β = " + (b/100).toFixed(2) + "。横轴为 log x，画出除以 √x 后的一对振荡项（略去固定系数与相位）。",
      plot(b, line, mark) {
        const env = t => Math.exp((b/100 - 0.5)*t);
        for (const sign of [1,-1]) line(t => [t,sign*env(t)], true);
        line(t => [t,env(t)*Math.cos(5*t)]);
        mark(5,env(5));
        return "从 x = 1 到 x = e⁵，相对包络变为原来的 " + env(5).toFixed(2) + " 倍。这里固定虚部为 5，仅演示单对项，未使用实际零点数据。";
      }, bounds: [0,5,-5,5], axis: "log x"
    },
    order: {
      label: "局部模型的消失阶 r", min: 0, max: 3, start: 1, step: 1,
      describe: r => "r = " + r + "。横轴 h = s − 1，主曲线为 h 的 " + r + " 次方，虚线为 |h|。",
      plot(r,line,mark) {
        line(h => [h, Math.abs(h)], true);
        line(h => [h,h**r]);
        mark(0, r === 0 ? 1 : 0);
        return "h 从 0.4 减半到 0.2，函数值之比为 " + (0.5**r) + "。在中心，首个非零导数为第 " + r + " 阶（零阶指函数值）。";
      }, bounds: [-1,1,-1.2,1.2], axis: "h"
    },
    cusp: {
      label: "沿参数 t 移动标记点", min: -100, max: 100, start: 60, step: 5,
      describe: n => "实切片上 t = " + (n/100).toFixed(2) + "。实线是尖点曲线，虚线是变换后的抛物线。纵轴分别读作 y 和 u。",
      plot(n,line,mark) {
        const t=n/100, x=t*t, y=x*t;
        line(v => [v*v,v], true, -1,1);
        line(v => [v*v,v*v*v], false,-1,1);
        mark(x,t,true); mark(x,y);
        return "x = " + (+x.toFixed(4)) + "，y = " + (+y.toFixed(5)) + "。"+ (n ? "斜率坐标 u = y/x = " + t + "。试试 t 的相反数。" : "原点不能直接相除。沿严格变换取极限，得到 u = 0。");
      }, bounds: [-.1,1.1,-1.12,1.12], axis: "x"
    }
  };
  window.CourseLearning.register("local-shapes", (root,{el,svg}) => {
    const spec = examples[root.dataset.shape];
    const [left,right,low,high] = spec.bounds;
    const input = el("input",{type:"range",min:spec.min,max:spec.max,value:spec.start,step:spec.step,style:"width:100%"});
    const desc=el("p"), result=el("p",{"aria-live":"polite"});
    const chart=svg("svg",{viewBox:"0 0 480 255",role:"img",style:"display:block;width:100%;max-width:660px;margin:auto;background:#f6faf7;border-radius:8px"});
    const X=x=>32+410*(x-left)/(right-left), Y=y=>224-206*(y-low)/(high-low);
    function line(f,dashed=false,a=left,b=right) {
      const points=Array.from({length:321},(_,i)=>{
        const [x,y]=f(a+(b-a)*i/320);
        return X(x).toFixed(2)+","+Y(y).toFixed(2);
      });
      chart.append(svg("polyline",{points:points.join(" "),fill:"none",stroke:dashed?"#b25425":"#04675e","stroke-dasharray":dashed?"6 4":"none","stroke-width":2.5}));
    }
    function mark(x,y,open) {
      chart.append(svg("circle",{cx:X(x),cy:Y(y),r:open?7:4,fill:open?"white":"#04675e",stroke:open?"#b25425":"#04675e","stroke-width":2}));
    }
    function render() {
      const v=Number(input.value);
      desc.textContent=spec.describe(v);
      chart.setAttribute("aria-label",desc.textContent);
      chart.replaceChildren(svg("path",{d:"M32 "+Y(0)+" H442 M"+X(0)+" 18 V224",stroke:"#829997",fill:"none"}));
      for (const [x,y,label] of [[32,245,left],[413,245,right],[220,245,spec.axis],[4,22,high],[3,224,low]]) {
        chart.append(svg("text",{x,y,fill:"#243e40","font-size":14},String(label)));
      }
      result.textContent=spec.plot(v,line,mark);
    }
    input.addEventListener("input",render);
    root.replaceChildren(el("label",{},[spec.label,input]),desc,chart,result);
    render();
  });
})();
