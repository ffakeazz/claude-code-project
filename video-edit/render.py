import subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
U='/root/.claude/uploads/ab60ef77-6315-5917-9fa3-4ce842154e96/'
W='/tmp/claude-0/s/840049857518/scratchpad/build/'
OUT=sys.argv[1]
def src(p): return U+[f for f in os.listdir(U) if f.startswith(p)][0]
beats=[14.35,14.72,15.09,15.46,15.84,16.21,16.56,16.93,17.3,17.65,18.02,18.39,18.76,19.13,19.48,19.85,20.22,20.57,20.94,21.32,21.69,22.06,22.41,22.78,23.15,23.5,23.87,24.24,24.61,24.98,25.33,25.7,26.08,26.45,26.82,27.17,27.54,27.89,28.26,28.63,28.98,29.35,29.72,30.09,30.46,30.84,31.18,31.56,31.93,32.3,32.65,33.02,33.39,33.76,34.11,34.48,34.85,35.22,35.57,35.94,36.32,36.66,37.04,37.41,37.78,38.15,38.52,38.87,39.24,39.61]
A0=beats[0]; FPS=30
D=beats.index(23.5)
# (source, src_start, from_beat_idx, to_beat_idx, punch, speed)
segs=[('1e80156b',0.9,0,8,False,1.0),        # умывание
      ('b7a2d83f',0.4,8,16,False,1.0),       # кофе + кот
      ('ee001237',0.3,16,D,False,1.0),       # кормит кота
      ('334eabcd',0.0,D,D+4,True,1.0),       # ДРОП: собирает волосы
      ('334eabcd',2.4,D+4,D+8,True,1.0),     # собирает сумку
      ('1f459785',0.0,D+8,D+12,True,1.25),   # POV улица
      ('1f459785',2.2,D+12,D+16,True,1.25),
      ('d2bbf94d',0.3,D+16,D+20,True,1.0),   # зал
      ('d2bbf94d',2.6,D+20,D+24,True,1.0),
      ('2cb5d715',0.2,D+24,D+28,True,1.0),   # готовит
      ('2cb5d715',2.2,D+28,D+32,True,1.0),
      ('9b8dd052',0.0,D+32,D+44,True,1.0)]   # ужин с котом — финал
files=[];tot=0
for i,(s,ss,a,b,punch,sp) in enumerate(segs):
    t1=round((beats[b]-A0)*FPS); n=t1-tot; tot=t1
    vf=f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale=1080:1920:flags=lanczos,eq=contrast=1.06:saturation=1.08:gamma=0.98"
    if punch: vf+=",zoompan=z='if(lt(on,6),1.14-0.0233*on,1)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30"
    f=W+f'seg{i:02d}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',src(s),'-an','-vf',vf,'-frames:v',str(n),'-c:v','libx264','-crf','16','-pix_fmt','yuv420p',f],check=True)
    files.append(f)
dur=tot/FPS; drop=(beats[D]-A0)
# title overlay (как в примере: маленький белый текст по центру + строка эмодзи)
img=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(img)
font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',40)
txt='my everyday routine'
w=d.textlength(txt,font=font); y=930
sh=Image.new('RGBA',img.size,(0,0,0,0)); ImageDraw.Draw(sh).text(((1080-w)/2,y+2),txt,font=font,fill=(0,0,0,150))
img=Image.alpha_composite(img,sh.filter(ImageFilter.GaussianBlur(3)))
ImageDraw.Draw(img).text(((1080-w)/2,y),txt,font=font,fill='white')
ef=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)
ems=['🧼','☕','🐈','🎒','🏋️','🍳','🌙']; sz=40; gap=6
x=(1080-(len(ems)*sz+(len(ems)-1)*gap))/2
for e in ems:
    t=Image.new('RGBA',(140,140),(0,0,0,0)); ImageDraw.Draw(t).text((0,0),e,font=ef,embedded_color=True)
    t=t.crop(t.getbbox()).resize((sz,sz),Image.LANCZOS); img.alpha_composite(t,(int(x),y+62)); x+=sz+gap
img.save(W+'title.png')
open(W+'list.txt','w').write(''.join(f"file '{f}'\n" for f in files))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',W+'list.txt','-ss',str(A0),'-t',str(dur),'-i',src('69da081a'),'-loop','1','-i',W+'title.png',
 '-filter_complex',
 f"[0:v]drawbox=c=white@1:t=fill:enable='between(t,{drop:.3f},{drop+0.1:.3f})',fade=t=out:st={dur-0.5:.3f}:d=0.5[v];"
 f"[v][2:v]overlay=0:0:shortest=1[vo];"
 f"[1:a]afade=t=in:d=0.3,afade=t=out:st={dur-0.6:.3f}:d=0.6[ao]",
 '-map','[vo]','-map','[ao]','-c:v','libx264','-crf','18','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(dur),OUT],check=True)
print('dur',dur,'drop',drop)
