const $ = id => document.getElementById(id);
const sea=$('sea'), c=sea.getContext('2d'), graph=$('chart').getContext('2d');
c.scale(2,2);
graph.scale(2,2);
function draw(state) {
  const {tick,fish,food,sharks,history}=state;
  c.clearRect(0,0,830,530);
  c.fillStyle='#295360';
  for(let x=10;x<830;x+=32) for(let y=10;y<530;y+=32) c.fillRect(x,y,1.5,1.5);
  c.strokeStyle='#205160';
  for(const [x,y] of [[20,24],[789,510],[480,-82],[160,553]]) {
    for(let r=30;r<180;r+=14){
      c.beginPath();
      for(let a=0;a<6.34;a+=.05){
        const d=r*(1+.11*Math.sin(4*a+r/90)+.06*Math.cos(7*a));
        c.lineTo(x+d*Math.cos(a),y+d*Math.sin(a)*.74);
      }
      c.stroke();
    }
  }
  function dot(x,y,r,color){
    c.fillStyle=color;c.beginPath();c.arc(x,y,r,0,7);c.fill();
  }
  for(const [x,y] of food){
    dot(x,y,8,'#ffcb6320');dot(x,y,5,'#ffcb6345');dot(x,y,3,'#ffcf73');
  }
  function swim([x,y,a],big){
    c.save();c.translate(x,y);c.rotate(a);
    if(big)c.scale(1.65,1.65);
    const wave=2*Math.sin(.45*tick+x/18);
    c.fillStyle=big?'#ce5360':'#19aca5';
    c.beginPath();c.moveTo(-5,0);c.lineTo(-13,wave-4);c.lineTo(-10,wave);c.lineTo(-13,wave+4);c.fill();
    c.beginPath();c.moveTo(4,0);c.lineTo(-4,-7);c.lineTo(-2,0);c.lineTo(-4,7);c.fill();
    c.fillStyle=big?'#ff796f':'#52efce';
    c.beginPath();c.moveTo(10,0);c.quadraticCurveTo(3,-8,-8,0);c.quadraticCurveTo(3,8,10,0);c.fill();
    dot(5,0,1.2,'#07141f');c.restore();
  }
  fish.forEach(f=>swim(f,false));sharks.forEach(f=>swim(f,true));
  $('gen').textContent=String(state.generation).padStart(3,'0');
  $('live').textContent=fish.length+' / 40 vivos';
  $('pred').textContent='Predadores  '+sharks.length;
  $('meals').textContent=state.meals;
  document.querySelector('progress').value=tick;
  graph.clearRect(0,0,230,130);
  graph.fillStyle='#294553';
  for(let y=5;y<=125;y+=30)graph.fillRect(0,y,230,1);
  const peak=Math.max(1,...history.map(row=>row[2]));
  for(const [i,id,title,color] of [[1,'avg','Média','#52efce'],[2,'best','Melhor','#ffcf73']]){
    $(id).textContent=title+' '+(history.length?history.at(-1)[i].toFixed(1):'—');
    graph.strokeStyle=color;graph.lineWidth=2;graph.beginPath();
    history.forEach((row,j)=>graph.lineTo(3+j*224/Math.max(1,history.length-1),125-120*row[i]/peak));
    graph.stroke();
  }
  if(history.length<2){
    graph.fillStyle='#a5bfcd';graph.font='14px system-ui';
    graph.fillText('Aguardando gerações…',32,60);
  }
}

let paused=false, speed=1, busy=false, ready=false;
const worker=new Worker('worker.js');
function send(...args){if(ready)worker.postMessage(args)}
function fail(){
  ready=false;
  $('status').textContent='Falha ao carregar o Python. Confira a conexão e recarregue a página.';
}
worker.onerror=fail;
worker.onmessage=({data})=>{
  if(data.error)return fail();
  if(data.csv){
    const a=document.createElement('a');
    const csv=['geracao,media,melhor,vivos,predadores_inicio,predadores_fim',...data.csv.map(row=>row.join(','))].join('\n');
    a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));
    a.download='historico.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
    return;
  }
  ready=true;
  if(data.command==='step')busy=false;
  $('status').textContent='Toque na água para adicionar alimento.';
  draw(data);
};
$('pause').onclick=()=>{paused=!paused;$('pause').textContent=paused?'Retomar':'Pausar'};
$('speed').onclick=()=>{speed=speed===8?1:speed*2;$('speed').textContent=speed+'×'};
$('reset').onclick=()=>send('reset');
$('save').onclick=()=>send('save');
$('plus').onclick=()=>send('adjust',1);
$('minus').onclick=()=>send('adjust',-1);
sea.onclick=e=>{
  const rect=sea.getBoundingClientRect();
  send('food',(e.clientX-rect.left)*830/rect.width,(e.clientY-rect.top)*530/rect.height);
};
setInterval(()=>{
  if(ready&&!paused&&!busy&&!document.hidden){busy=true;send('step',speed)}
},1000/30);
