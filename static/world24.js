export class WorldArt {
 constructor(){this.images={};this.patterns={};for(const n of ['meadow','stone','water']){let im=new Image();im.src='/art/'+n+'.png';this.images[n]=im}}
 texture(c,name,alpha,draw){const im=this.images[name];if(!im?.complete||!im.naturalWidth)return;c.save();c.globalAlpha=alpha;c.fillStyle=this.patterns[name]??=c.createPattern(im,'repeat');draw(c);c.restore()}
 ellipse(c,x,y,rx,ry){c.beginPath();c.ellipse(x,y,rx,ry,0,0,Math.PI*2);c.fill()}
 ground(c){this.texture(c,'meadow',.38,c=>this.ellipse(c,600,333,432,220));}
 sea(c){this.texture(c,'water',.18,c=>c.fillRect(-3000,-3000,6000,6000));}
 stone(c){this.texture(c,'stone',.20,c=>c.fillRect(49,67,902,506));}
 terrace(c){c.save();for(let j=0;j<3;j++){let x=545+j*60,y=177-j*8;let g=c.createLinearGradient(x,y-52,x,y+25);g.addColorStop(0,'#a6b67b');g.addColorStop(.58,'#809659');g.addColorStop(1,'#5c7050');c.fillStyle='#425d4566';this.ellipse(c,x+5,y+13,68,24);c.fillStyle=g;this.ellipse(c,x,y,68,25);c.strokeStyle='#bdc28a88';c.lineWidth=2;c.beginPath();c.ellipse(x,y-6,58,17,0,Math.PI,Math.PI*2);c.stroke()}c.restore()}
 trail(c,x,y,t){c.save();c.strokeStyle='#f5df9a';c.lineWidth=2;c.beginPath();c.arc(x,y,19+Math.sin(t*3)*3,0,Math.PI*2);c.stroke();c.fillStyle='#e6c77833';this.ellipse(c,x,y,22,22);c.restore()}
}
