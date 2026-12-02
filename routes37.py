"""Execute the actual browser route code with server geometry and compare sampled collision results."""
import json,random,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import navigation,main,life,town,exploration
from activities import migrate
w=migrate({'bridge':0,'coins':0,'materials':0,'plants':[],'furniture':[]});w['bridge']=0;w['interior']=[{'slot':0,'item':'sofa'}]
r={'world':w,'voyage33':{'island':'fern'}};geometry=navigation.geometry(r)
rng=random.Random(37);samples=[]
for scene,g in geometry.items():
    for i in range(160):
        x,y=rng.uniform(170,1030),rng.uniform(130,560)
        valid=(175<=x<=1025 and 145<=y<=555 and main.walkable(x,y,w)) if scene=='home' else life.walkable(w,x,y) if scene=='interior' else town.walkable(x,y,scene) if scene in ('town','sea') else exploration.walkable(r,x,y) if scene=='island' else navigation.walkable(scene,x,y) if scene in navigation.OBSTACLES else 195<=x<=1005 and 170<=y<=545
        samples.append([scene,x,y,valid])
source=(ROOT/'static/world25.js').read_text().replace('export ','')
source+='\nconst geometry='+json.dumps(geometry)+';const samples='+json.dumps(samples)+';\n'
source+=r'''
const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
for(const [s,x,y,valid] of samples)assert(terrainValid(geometry[s],x,y)===valid,`collision mismatch ${s} ${x} ${y}`);
console.log('PASS '+samples.length+' geometry samples agree with Python server');
for(const [scene,a,b,boat] of [['forest',[310,235],[600,235],false],['mountain',[310,230],[600,230],false],['town',[250,220],[490,220],false],['home',[520,340],[680,340],false],['interior',[350,270],[500,270],false],['sea',[360,265],[710,265],true],['island',[340,240],[570,240],false]]){
 const g=geometry[scene],path=terrainRoute(g,a,b,boat);assert(!segmentClear(g,a,b,boat),scene+' direct route should be blocked');assert(path&&path.length>2,scene+' route not found');for(let i=1;i<path.length;i++)assert(segmentClear(g,path[i-1],path[i],boat),scene+' invalid route segment');console.log('PASS '+scene+' detour '+JSON.stringify(path));
}
assert(terrainRoute(geometry.forest,[310,235],[440,235])===null,'blocked goal');console.log('PASS blocked destination');
'''
subprocess.run(['node','--input-type=module'],input=source,text=True,check=True)
