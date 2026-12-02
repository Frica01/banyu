"""RC8 individualized directional and gesture sprites. 5 columns, 4 rows, 224px frames.
Rows: front, side (right), back, sitting/reach/wave/embrace. Same foot anchor.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import math
ROOT=Path(__file__).resolve().parents[1]/'static/art/v25'
S=2

def character(key,phase=None,battle=False,direction="front",gesture=None,gait=None,custom=None,accessory=None):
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
    palette={'warden':((87,145,141),(46,92,100),(92,64,52),(63,90,106)), 'warden-alt':((202,143,96),(136,91,73),(75,58,56),(97,114,116)), 'mystic':((174,132,160),(115,82,127),(99,66,54),(83,97,107)), 'mystic-alt':((132,167,115),(72,115,89),(72,58,61),(99,115,91)), 'ranger30':((112,155,109),(70,108,86),(109,75,49),(72,94,93)), 'warden-sailor':((115,158,192),(64,103,147),(73,54,47),(63,81,106)), 'mystic-garden':((229,176,127),(169,112,86),(91,58,45),(99,115,91))}
    cloth,shade,hair,pants=palette[key]; long=key.startswith('mystic'); bob=0 if phase is None else [-1,1,-1,1][phase]; swing=0 if phase is None else [0,7,0,-7][phase]; skin=(249,212,178); skin2=(205,144,114);edge=(63,65,62,255)
    skirt=long
    if custom is not None:
        style,lower=custom; long=style in ('long','bob'); skirt=lower=='skirt'
        cloth,shade,hair,pants=(28,192,28),(12,112,12),(25,38,180),(183,24,171)
    if gait is not None:
        theta=gait*math.pi/4; bob=-round(1.6*(1-math.cos(2*theta))/2); swing=0
    # feet and legs; compact body and large head distinguish cozy stylized silhouettes
    if gait is None:
        for off,sign in [(-15,1),(15,-1)]:
            x=112+off+swing*sign; y=186+abs(swing)*.3
            if direction=="side":x=112+off*.48+swing*sign*1.4
            if gesture=="sit":x=112+off*1.2; y=186
            rounded((x-9,157+bob,x+10,y+15),8,pants);ellipse((x-12,y+7,x+15,y+25),(119,94,75),(65,62,57))
            line([(x-7,y+11),(x+8,y+10)],(172,143,109),2)
    else:
        def sole_y(u):
            travel=math.cos(u); depth=travel*5*(1 if direction=='front' else -1) if direction!='side' else 0
            return 211-max(0,math.sin(u))*11+depth-abs(depth)
        offset=211-max(sole_y(theta),sole_y(theta+math.pi))
        for sign in (-1,1):
            u=theta+(math.pi if sign<0 else 0)
            travel=math.cos(u); lift=max(0,math.sin(u))*11
            hipx=112+sign*(5 if direction=='side' else 14)
            footx=hipx+travel*23 if direction=='side' else hipx+travel*1.5
            sole=sole_y(u)+offset
            knee=(hipx+(footx-hipx)*.54,181-lift*.38+bob)
            color=dark(pants,.82) if sign<0 and direction=='side' else pants
            line([(hipx,163+bob),knee,(footx,sole-12)],color,16)
            ellipse((footx-10,sole-15,footx+(16 if direction=='side' else 11),sole),(119,94,75),(65,62,57))
            line([(footx-6,sole-10),(footx+7,sole-10)],(172,143,109),2)
    if long:ellipse((62,53+bob,163,(137 if custom and style=='bob' else 161)+bob),tuple(min(255,x+26) for x in hair),dark(hair,.7))
    # arms behind the torso; hands stay recognizable when walking
    if gait is None:
        ellipse((65-swing*.4,119+bob,92-swing*.4,170+bob),cloth,shade);ellipse((66-swing*.4,155+bob,85-swing*.4,176+bob),skin,skin2)
        ellipse((135+swing*.4,119+bob,162+swing*.4,169+bob),cloth,shade);ellipse((146+swing*.4,155+bob,165+swing*.4,176+bob),skin,skin2)
    else:
        for sign in (-1,1):
            u=theta+(math.pi if sign<0 else 0)
            sx=112+sign*(15 if direction=='side' else 34)
            ax=sx-math.cos(u)*(15 if direction=='side' else 3)
            ay=168+bob+math.sin(u)*4
            line([(sx,127+bob),((sx+ax)/2,149+bob),(ax,ay-6)],shade,15)
            ellipse((ax-8,ay-9,ax+8,ay+7),skin,skin2)
    ellipse((76,112+bob,148,183+bob),cloth,shade)
    if skirt:
        hem=dark(pants,.74) if custom else shade
        if custom:
            poly([(88,145+bob),(136,145+bob),(158,181+bob),(148,188+bob),(76,188+bob),(66,181+bob)],hem)
            for xx in (89,104,120,135):line([(112+(xx-112)*.55,151+bob),(xx,184+bob)],dark(pants,.57),2)
            line([(76,181+bob),(148,181+bob)],tuple(min(255,x+27) for x in pants),2)
        else:
            poly([(83,145+bob),(141,145+bob),(152,186+bob),(73,186+bob)],hem)
            line([(85,180+bob),(139,180+bob)],tuple(min(255,x+27) for x in cloth),2)
    else:rounded((80,153+bob,145,177+bob),9,shade)
    # cardigan seam, collar, tiny belt bag
    if custom is None:
        line([(112,127+bob),(113,171+bob)],dark(shade),2);poly([(90,119+bob),(112,141+bob),(135,119+bob),(126,116+bob),(112,129+bob),(99,116+bob)],(244,231,197));rounded((121,154+bob,141,173+bob),4,(160,124,86));line([(122,159+bob),(140,159+bob)],(223,190,136),2)
    else:
        poly([(92,119+bob),(112,132+bob),(132,119+bob),(125,116+bob),(112,123+bob),(99,116+bob)],(248,236,214))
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
        ellipse((58,54+bob,80,121+bob),hair,dark(hair));ellipse((147,55+bob,165,120+bob),hair,dark(hair));
        if custom is None:ellipse((146,47+bob,160,61+bob),cloth,shade);ellipse((151,48+bob,158,55+bob),(247,222,164),(218,169,103))
    elif key=='warden-alt' and custom is None:
        rounded((65,36+bob,158,54+bob),8,(166,112,80));line([(70,42+bob),(151,42+bob)],(216,160,111),3)
    if direction=='back':
        # Replace face and collar, leaving outfit silhouette and feet intact.
        ellipse((76,112+bob,148,183+bob),cloth,shade)
        if skirt:poly([(83,145+bob),(141,145+bob),(152,186+bob),(73,186+bob)],dark(pants,.74) if custom else shade)
        else:rounded((80,153+bob,145,177+bob),9,shade)
        line([(87,125+bob),(112,133+bob),(137,125+bob)],dark(shade),2)
        ellipse((58,21+bob,166,130+bob),tuple(min(255,x+39) for x in hair),dark(hair,.72))
        if long:ellipse((61,51+bob,164,(137 if custom and style=='bob' else 162)+bob),hair,dark(hair,.65))
        line([(75,44+bob),(97,32+bob),(123,33+bob),(143,45+bob)],tuple(min(255,x+44) for x in hair),3)
        if not long:line([(87,118+bob),(112,129+bob),(137,118+bob)],shade,3)
        if custom is None:rounded((97,151+bob,127,174+bob),6,(161,126,88));line([(100,158+bob),(124,158+bob)],(217,184,129),2)
    elif direction=='side':
        # A genuine right-facing profile: one visible eye, nose, ear and side-swept hair.
        ellipse((58,21+bob,161,125+bob),tuple(min(255,x+39) for x in hair),dark(hair,.72))
        ellipse((93,48+bob,165,122+bob),skin,skin2)
        ellipse((151,83+bob,174,98+bob),skin,skin2)
        ellipse((87,78+bob,107,100+bob),skin,skin2)
        poly([(64,73+bob),(68,42+bob),(91,27+bob),(138,29+bob),(157,52+bob),(151,76+bob),(134,60+bob),(118,70+bob),(103,62+bob),(96,82+bob),(81,87+bob)],hair)
        ellipse((144,78+bob,151,88+bob),(65,70,65),(49,54,56));ellipse((146,79+bob,148,82+bob),(240,234,216),(240,234,216))
        line([(151,102+bob),(160,102+bob)],(147,91,79),2)
        if long:ellipse((58,54+bob,93,(123 if custom and style=='bob' else 147)+bob),hair,dark(hair))
        line([(74,44+bob),(100,34+bob),(125,38+bob)],tuple(min(255,x+44) for x in hair),3)
    if gesture in ('wave','reach','embrace','pairhold','pairemb','pairdance'):
        # Distinct arms, not only a rotated standing pose.
        target={'wave':(176,89),'reach':(184,145),'embrace':(179,126),'pairhold':(158,151),'pairemb':(157,125),'pairdance':(158,135)}[gesture]
        line([(148,135), (166 if gesture in ('wave','reach','embrace') else 151,139 if gesture in ('reach','pairhold') else 115),target],shade,16)
        ellipse((target[0]-9,target[1]-10,target[0]+9,target[1]+10),skin,skin2)
        if gesture=='wave':
            for i in range(3):line([(target[0]-6+i*5,target[1]-5),(target[0]-6+i*5,target[1]-15)],skin,4)
    # Individual silhouettes and clothes, including profile/back views.
    if custom is not None:
        if style=='bun':
            bx=91 if direction=='side' else 139
            ellipse((bx-20,6+bob,bx+20,43+bob),tuple(min(255,x+26) for x in hair),dark(hair,.65))
            line([(bx-10,16+bob),(bx,12+bob),(bx+12,18+bob)],tuple(min(255,x+44) for x in hair),2)
        elif style=='long' and direction!='back':
            line([(70,89+bob),(67,118+bob),(73,143+bob)],tuple(min(255,x+22) for x in hair),2)
            if direction=='front':line([(156,88+bob),(158,119+bob),(151,143+bob)],tuple(min(255,x+22) for x in hair),2)
        elif style=='bob' and direction!='back':
            if direction=='front':ellipse((56,73+bob,82,132+bob),hair,dark(hair,.7));ellipse((147,73+bob,168,132+bob),hair,dark(hair,.7))
            else:ellipse((57,76+bob,89,130+bob),hair,dark(hair,.7))
    elif key=='warden':
        # Side-parted hair, denim jacket and contrasting shoulder seam.
        if direction!='back':line([(79,48+bob),(94,35+bob),(116,31+bob),(132,39+bob)],(151,110,78),4)
        line([(85,137+bob),(96,137+bob),(96,148+bob),(85,148+bob)],(185,207,193),2)
        if direction=='back':line([(88,139+bob),(136,139+bob)],(185,207,193),3)
    elif key=='warden-alt':
        # Traveler's cap and ochre neck scarf; distinctly different silhouette.
        ellipse((60,12+bob,163,55+bob),(210,164,109),(151,99,64));rounded((59,43+bob,165,54+bob),5,(117,85,63))
        if direction!='back':ellipse((90 if direction=='side' else 59,45+bob,177 if direction=='side' else 165,57+bob),(215,172,121),(159,112,73))
        rounded((86,113+bob,138,126+bob),6,(224,196,133));poly([(125,121+bob),(137,122+bob),(141,146+bob),(129,141+bob)],(196,156,98))
    elif key=='mystic':
        # A high side bun with ribbon and lavender pinafore.
        ellipse((121,11+bob,157,50+bob),(147,104,75),(78,51,47));ellipse((144,40+bob,164,60+bob),(231,187,176),(175,119,150))
        if direction!='back':
            poly([(88,128+bob),(100,128+bob),(103,154+bob),(124,154+bob),(127,128+bob),(138,128+bob),(145,180+bob),(80,180+bob)],(215,179,198));line([(87,169+bob),(138,169+bob)],(243,217,208),2)
    elif key=='mystic-alt':
        # Round glasses, botanical hair clip and cream apron.
        ellipse((57,27+bob,85,60+bob),(113,155,102),(64,106,78));poly([(66,47+bob),(61,27+bob),(77,40+bob)],(224,216,151))
        if direction=='front':
            d.ellipse(tuple(round(v*S) for v in (91,73+bob,111,94+bob)),outline=(104,89,71),width=2*S);d.ellipse(tuple(round(v*S) for v in (122,73+bob,142,94+bob)),outline=(104,89,71),width=2*S);line([(111,82+bob),(122,82+bob)],(104,89,71),2)
        elif direction=='side':d.ellipse(tuple(round(v*S) for v in (137,73+bob,159,95+bob)),outline=(104,89,71),width=2*S)
        if direction!='back':rounded((88,139+bob,136,179+bob),7,(230,222,186));line([(93,157+bob),(131,157+bob)],(161,153,117),2)
    elif key=='warden-sailor':
        # Sailor cap, navy collar and striped shirt, visible from all directions.
        ellipse((58,13+bob,167,60+bob),(240,235,211),(167,191,200));rounded((62,45+bob,164,56+bob),6,(69,101,145))
        poly([(84,117+bob),(140,117+bob),(136,141+bob),(112,147+bob),(88,141+bob)],(235,231,213))
        if direction!='back':poly([(106,132+bob),(118,132+bob),(123,156+bob),(109,151+bob)],(172,90,77))
        for yy in (155,168):line([(86,yy+bob),(138,yy+bob)],(212,229,223),3)
    elif key=='mystic-garden':
        # Wide straw hat, sunflower clip and warm linen gardening dress.
        ellipse((38,25+bob,187,62+bob),(233,195,118),(166,120,72));ellipse((69,11+bob,155,48+bob),(239,207,139),(188,143,79));rounded((72,38+bob,152,48+bob),5,(145,111,83))
        for a in range(0,8):
            px,py=151+math.cos(a*math.pi/4)*8,42+bob+math.sin(a*math.pi/4)*8
            ellipse((px-4,py-4,px+4,py+4),(255,223,126),(213,162,77))
        ellipse((147,38+bob,155,46+bob),(154,104,57),(111,74,50))
        if direction!='back':rounded((86,142+bob,138,181+bob),6,(235,225,180));rounded((103,157+bob,126,173+bob),4,(157,181,124))
    else:
        # Ranger hood band and leaf brooch.
        ellipse((54,16+bob,170,62+bob),(137,174,113),(73,111,78));rounded((62,45+bob,164,54+bob),6,(80,119,80));poly([(130,124+bob),(146,115+bob),(143,133+bob),(132,139+bob)],(237,221,153))
    if gait is not None and direction=='side':
        # Near arm is layered over the jacket, not hidden behind the torso.
        # Swing against the visible leg and keep the shoulder in place.
        ax=99-math.cos(theta)*17; ay=168+bob+math.sin(theta)*4
        line([(99,128+bob),(99+(ax-99)*.55,148+bob),(ax,ay-7)],dark(shade,.85),18)
        line([(99,129+bob),(99+(ax-99)*.55,148+bob),(ax,ay-7)],cloth,14)
        ellipse((ax-8,ay-9,ax+8,ay+7),skin,skin2)
    if battle:
        # Role silhouettes use the same body/head as everyday outfits, with distinct equipment.
        if key=='warden':
            ellipse((53,120+bob,83,150+bob),(186,202,193),(93,123,130));poly([(163,141+bob),(191,103+bob),(196,109+bob),(170,147+bob)],(204,223,215));line([(158,137+bob),(175,151+bob)],(151,114,76),4)
        elif key=='ranger30':
            line([(171,115+bob),(190,136+bob),(184,168+bob)],(134,89,56),4);line([(171,115+bob),(184,168+bob)],(236,222,178),1)
        else:
            line([(171,113+bob),(169,190+bob)],(127,90,67),5);ellipse((159,100+bob,181,121+bob),(226,240,205),cloth)
    if accessory is not None:
        # Render a transparent, pose-aligned accessory overlay. Sitting applies the same transform.
        im=Image.new('RGBA',(224*S,224*S));d=ImageDraw.Draw(im)
        if accessory=='bow':
            x=85 if direction=='side' else 146
            poly([(x,43+bob),(x-18,34+bob),(x-16,54+bob),(x,48+bob)],(219,128,153));poly([(x,43+bob),(x+18,34+bob),(x+15,54+bob),(x,48+bob)],(237,165,178));ellipse((x-5,40+bob,x+5,51+bob),(250,202,203),(191,103,135))
        elif accessory=='beret':
            ellipse((57,8+bob,167,57+bob),(205,145,163),(144,82,114));rounded((64,43+bob,160,55+bob),5,(137,78,106));line([(111,11+bob),(116,5+bob)],(137,78,106),3)
        elif accessory=='sunhat':
            ellipse((39,35+bob,185,63+bob),(239,210,153),(181,139,87));ellipse((68,9+bob,156,51+bob),(247,218,160),(199,151,93));rounded((70,36+bob,154,47+bob),5,(124,162,153));ellipse((143,35+bob,155,47+bob),(250,216,183),(201,151,120))
        elif accessory=='glasses' and direction!='back':
            xs=(147,) if direction=='side' else (101,132)
            for x in xs:d.ellipse(((x-13)*S,(73+bob)*S,(x+13)*S,(96+bob)*S),outline=(119,83,72,255),width=2*S)
            if direction=='front':line([(114,82+bob),(119,82+bob)],(119,83,72),2)
            else:line([(135,80+bob),(113,78+bob)],(119,83,72),2)
        elif accessory=='scarf':
            rounded((88,113+bob,137,126+bob),6,(191,104,112));line([(92,117+bob),(133,117+bob)],(244,173,164),2)
            if direction!='back':poly([(125,122+bob),(136,121+bob),(143,149+bob),(130,145+bob)],(205,119,129));line([(131,140+bob),(141,144+bob)],(248,192,174),2)
    if gesture=='sit':
        # Lower the torso/head as one piece; bent legs remain at the same ground anchor.
        body=im.crop((0,0,224*S,178*S));im=Image.new('RGBA',(224*S,224*S));d=ImageDraw.Draw(im)
        im.alpha_composite(body.resize((224*S,158*S),Image.Resampling.LANCZOS),(0,30*S))
        if accessory is None:
            for x in (96,128):
                rounded((x-13,171,x+14,199),9,pants);ellipse((x-15,189,x+16,212),(119,94,75),(65,62,57))
            if custom and skirt:rounded((77,166,147,187),9,dark(pants,.74))
    return im.resize((224,224),Image.Resampling.LANCZOS)


if __name__=='__main__':
    for key in ('warden','warden-alt','mystic','mystic-alt','ranger30'):
        for battle in (False,True):
            if not battle and key=='ranger30':continue
            stem='rc8-'+('battle-' if battle else 'daily-')+key
            sheet=Image.new('RGBA',(1120,896 if battle else 1120))
            for row,direction in enumerate(('front','side','back')):
                for col in range(5):sheet.alpha_composite(character(key,None if col==0 else col-1,battle,direction),(224*col,224*row))
            for col,gesture in enumerate(('sit','reach','wave','embrace')):sheet.alpha_composite(character(key,None,battle,'side' if gesture in ('reach','embrace') else 'front',gesture),(224*col,672))
            if not battle:
                for i in range(4):
                    n=19+i;sheet.alpha_composite(character(key,i,False,'front','reach'),(n%5*224,n//5*224))
            sheet.save(ROOT/(stem+'.webp'),lossless=True,method=4)
            if battle and key!='warden-alt':
                role={'warden':'vanguard','ranger30':'ranger','mystic':'arcanist','mystic-alt':'support'}[key]
                portrait=character(key,None,True).crop((38,0,186,148)).resize((128,128),Image.Resampling.LANCZOS)
                portrait.save(ROOT/f'rc8-portrait-{role}.webp',lossless=True)
            if not battle:character(key).save(ROOT/f'rc8-idle-{key}.webp',lossless=True)
