const base = 'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
async function init() {
  importScripts(base + 'pyodide.js');
  const [py, source] = await Promise.all([
    loadPyodide({indexURL:base}),
    fetch('ocean.py').then(r => r.text())
  ]);
  py.runPython(source + `
import json
m = Ocean()
def update(command, x, y):
    global m
    if command == 'reset':
        m = Ocean()
    elif command == 'food' and len(m.food)<150:
        m.food.append((x,y))
    elif command == 'adjust':
        m.adjust(x)
    elif command == 'step':
        for _ in range(x):
            m.step()
    elif command == 'save':
        return json.dumps(dict(csv=m.history))
    return json.dumps(dict(
        fish=[[f.x,f.y,f.angle] for f in m.school if f.alive],
        sharks=m.sharks, food=m.food, tick=m.tick, generation=len(m.history)+1,
        meals=sum(f.meals for f in m.school), history=m.history[-50:]
    ))
`);
  const update = py.globals.get('update');
  self.onmessage = ({data}) => {
    const [command,x=0,y=0] = data;
    postMessage({...JSON.parse(update(command,x,y)),command});
  };
  postMessage(JSON.parse(update('ready',0,0)));
}
init().catch(e => postMessage({error:String(e)}));
