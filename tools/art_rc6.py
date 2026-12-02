"""RC6 original directional and gesture sprites. 5 columns, 4 rows, 224px frames.
Rows: front, side (right), back, sitting/reach/wave/embrace. Same foot anchor.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
ROOT=Path(__file__).resolve().parents[1]/'static/art/v25'
S=2

def character(key,phase=None,battle=False,direction="front",gesture=None):
    im=Image.new('RGBA',(224*S,224*S)); d=ImageDraw.Draw(im)
    # softly shaded shapes, lit from upper left; all coordinates use a 224-square canvas
    def ellipse(box,top,bottom,outline=None):
        x0,y0,x1,y1=[round(x*S) for x in box]; w,h=x1-x0,y1-y0
        if w<=0 or h<=0:return
        mask=Image.new('L',(w,h));ImageDraw.Draw(mask).ellipse((0,0,w-1,h-1),fill=255)
        yy,xx=np.mgrid[:h,:w];t=np.clip(.76*yy/max(1,h-1)+.24*xx/max(1,w-1),0,1)[...,None]
        rgb=np.uint8(np.array(top)*(1-t)+np.array(bottom)*t);a=Image.fromarray(rgb,'RGB').convert('RGBA');a.putalpha(mask);im.alpha_composite(a,(x0,y0))
        if outline:d.ellipse((x0,y0,x1-1,y1-1),outline=outline,width=2*S)
    def line(coords,c,width=2):d.line([(round(x*S),round(y*S)) for x,y in coords],fill=c,width=width*S,joint='curve')
    def poly(coords,c):d.polygon([(round(x*S),round(y*S)) for x,y in coords],fill=c)
    def rounded(box,r,fill,outline=None,width=1):d.rounded_rectangle(tuple(round(x*S) for x in box),radius=r*S,fill=fill,outline=outline,width=width*S)
    def dark(c,k=.78):return tuple(round(x*k) for x in c)
    palette={'warden':((87,145,141),(46,92,100),(92,64,52),(63,90,106)), 'warden-alt':((202,143,96),(136,91,73),(75,58,56),(97,114,116)), 'mystic':((174,132,160),(115,82,127),(99,66,54),(83,97,107)), 'mystic-alt':((132,167,115),(72,115,89),(72,58,61),(99,115,91)), 'ranger30':((112,155,109),(70,108,86),(109,75,49),(72,94,93))}
    cloth,shade,hair,pants=palette[key]; long=key.startswith('mystic'); bob=0 if phase is None else [-1,1,-1,1][phase]; swing=0 if phase is None else [0,7,0,-7][phase]; skin=(249,212,178); skin2=(205,144,114);edge=(63,65,62,255)
    # feet and legs; compact body and large head distinguish cozy stylized silhouettes
    for off,sign in [(-15,1),(15,-1)]:
        x=112+off+swing*sign; y=186+abs(swing)*.3
        if direction=="side":x=112+off*.48+swing*sign*1.4
        if gesture=="sit":x=112+off*1.2; y=186
        rounded((x-9,157+bob,x+10,y+15),8,pants);ellipse((x-12,y+7,x+15,y+25),(119,94,75),(65,62,57))
        line([(x-7,y+11),(x+8,y+10)],(172,143,109),2)
    if long:ellipse((62,53+bob,163,161+bob),tuple(min(255,x+26) for x in hair),dark(hair,.7))
    # arms behind the torso; hands stay recognizable when walking
    ellipse((65-swing*.4,119+bob,92-swing*.4,170+bob),cloth,shade);ellipse((66-swing*.4,155+bob,85-swing*.4,176+bob),skin,skin2)
    ellipse((135+swing*.4,119+bob,162+swing*.4,169+bob),cloth,shade);ellipse((146+swing*.4,155+bob,165+swing*.4,176+bob),skin,skin2)
    ellipse((76,112+bob,148,183+bob),cloth,shade)
    if long:poly([(83,145+bob),(141,145+bob),(152,186+bob),(73,186+bob)],shade);line([(85,180+bob),(139,180+bob)],tuple(min(255,x+27) for x in cloth),2)
    else:rounded((80,153+bob,145,177+bob),9,shade)
    # cardigan seam, collar, tiny belt bag
    line([(112,127+bob),(113,171+bob)],dark(shade),2);poly([(90,119+bob),(112,141+bob),(135,119+bob),(126,116+bob),(112,129+bob),(99,116+bob)],(244,231,197));rounded((121,154+bob,141,173+bob),4,(160,124,86));line([(122,159+bob),(140,159+bob)],(223,190,136),2)
    ellipse((97,100+bob,127,128+bob),skin,skin2)
    # hair mass, ears and face. Eyes intentionally small, not exaggerated anime.
    ellipse((58,21+bob,166,123+bob),tuple(min(255,x+39) for x in hair),dark(hair,.72))
    ellipse((62,74+bob,82,97+bob),skin,skin2);ellipse((146,72+bob,166,95+bob),skin,skin2)
    ellipse((75,47+bob,155,121+bob),skin,skin2)
    poly([(66,73+bob),(68,42+bob),(91,27+bob),(138,29+bob),(162,52+bob),(154,78+bob),(139,57+bob),(128,67+bob),(108,54+bob),(91,72+bob),(78,78+bob)],hair)
    line([(75,45+bob),(94,34+bob),(116,34+bob),(135,41+bob)],tuple(min(255,x+44) for x in hair),3)
    for x in [101,132]:
        ellipse((x-4,80+bob,x+4,89+bob),(65,70,65),(49,54,56));ellipse((x-1,81+bob,x+1,83+bob),(240,234,216),(240,234,216));line([(x-6,75+bob),(x+4,74+bob)],dark(hair),2)
    ellipse((86,94+bob,98,100+bob),(240,168,150),(220,139,126));ellipse((136,94+bob,148,100+bob),(240,168,150),(220,139,126));line([(115,100+bob),(119,102+bob),(124,100+bob)],(147,91,79),2)
    if long:
        ellipse((58,54+bob,80,121+bob),hair,dark(hair));ellipse((147,55+bob,165,120+bob),hair,dark(hair));ellipse((146,47+bob,160,61+bob),cloth,shade);ellipse((151,48+bob,158,55+bob),(247,222,164),(218,169,103))
    elif key=='warden-alt':
        rounded((65,36+bob,158,54+bob),8,(166,112,80));line([(70,42+bob),(151,42+bob)],(216,160,111),3)
    if direction=='back':
        # Replace face and collar, leaving outfit silhouette and feet intact.
        ellipse((76,112+bob,148,183+bob),cloth,shade)
        if long:poly([(83,145+bob),(141,145+bob),(152,186+bob),(73,186+bob)],shade)
        else:rounded((80,153+bob,145,177+bob),9,shade)
        line([(87,125+bob),(112,133+bob),(137,125+bob)],dark(shade),2)
        ellipse((58,21+bob,166,130+bob),tuple(min(255,x+39) for x in hair),dark(hair,.72))
        if long:ellipse((61,51+bob,164,162+bob),hair,dark(hair,.65))
        line([(75,44+bob),(97,32+bob),(123,33+bob),(143,45+bob)],tuple(min(255,x+44) for x in hair),3)
        if not long:line([(87,118+bob),(112,129+bob),(137,118+bob)],shade,3)
        rounded((97,151+bob,127,174+bob),6,(161,126,88));line([(100,158+bob),(124,158+bob)],(217,184,129),2)
    elif direction=='side':
        # A genuine right-facing profile: one visible eye, nose, ear and side-swept hair.
        ellipse((58,21+bob,161,125+bob),tuple(min(255,x+39) for x in hair),dark(hair,.72))
        ellipse((93,48+bob,165,122+bob),skin,skin2)
        ellipse((151,83+bob,174,98+bob),skin,skin2)
        ellipse((87,78+bob,107,100+bob),skin,skin2)
        poly([(64,73+bob),(68,42+bob),(91,27+bob),(138,29+bob),(157,52+bob),(151,76+bob),(134,60+bob),(118,70+bob),(103,62+bob),(96,82+bob),(81,87+bob)],hair)
        ellipse((144,78+bob,151,88+bob),(65,70,65),(49,54,56));ellipse((146,79+bob,148,82+bob),(240,234,216),(240,234,216))
        line([(151,102+bob),(160,102+bob)],(147,91,79),2)
        if long:ellipse((58,54+bob,93,147+bob),hair,dark(hair))
        line([(74,44+bob),(100,34+bob),(125,38+bob)],tuple(min(255,x+44) for x in hair),3)
    if gesture in ('wave','reach','embrace'):
        # Distinct arms, not only a rotated standing pose.
        target={'wave':(176,89),'reach':(184,145),'embrace':(179,126)}[gesture]
        line([(148,135), (166,139 if gesture=='reach' else 115),target],shade,16)
        ellipse((target[0]-9,target[1]-10,target[0]+9,target[1]+10),skin,skin2)
        if gesture=='wave':
            for i in range(3):line([(target[0]-6+i*5,target[1]-5),(target[0]-6+i*5,target[1]-15)],skin,4)
    if battle:
        # Role silhouettes use the same body/head as everyday outfits, with distinct equipment.
        if key=='warden':
            ellipse((53,120+bob,83,150+bob),(186,202,193),(93,123,130));poly([(163,141+bob),(191,103+bob),(196,109+bob),(170,147+bob)],(204,223,215));line([(158,137+bob),(175,151+bob)],(151,114,76),4)
        elif key=='ranger30':
            line([(171,115+bob),(190,136+bob),(184,168+bob)],(134,89,56),4);line([(171,115+bob),(184,168+bob)],(236,222,178),1)
        else:
            line([(171,113+bob),(169,190+bob)],(127,90,67),5);ellipse((159,100+bob,181,121+bob),(226,240,205),cloth)
    if gesture=='sit':
        # Lower the torso/head as one piece; bent legs remain at the same ground anchor.
        body=im.crop((0,0,224*S,178*S));im=Image.new('RGBA',(224*S,224*S));d=ImageDraw.Draw(im)
        im.alpha_composite(body.resize((224*S,158*S),Image.Resampling.LANCZOS),(0,30*S))
        for x in (96,128):
            rounded((x-13,171,x+14,199),9,pants);ellipse((x-15,189,x+16,212),(119,94,75),(65,62,57))
    return im.resize((224,224),Image.Resampling.LANCZOS)

if __name__=='__main__':
    for key in ('warden','warden-alt','mystic','mystic-alt','ranger30'):
        for battle in (False,True):
            if not battle and key=='ranger30':continue
            stem='rc6-'+('battle-' if battle else 'daily-')+key
            sheet=Image.new('RGBA',(1120,896))
            for row,direction in enumerate(('front','side','back')):
                for col in range(5):
                    sheet.alpha_composite(character(key,None if col==0 else col-1,battle,direction),(224*col,224*row))
            for col,gesture in enumerate(('sit','reach','wave','embrace')):
                sheet.alpha_composite(character(key,None,battle,'side' if gesture in ('reach','embrace') else 'front',gesture),(224*col,672))
            sheet.save(ROOT/(stem+'.webp'),lossless=True,method=5)
