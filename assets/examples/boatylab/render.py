import sys, argparse, json, shutil
import numpy as np, cv2, cairosvg, io, subprocess
from PIL import Image
from pathlib import Path
from xml.etree import ElementTree as ET
P=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description='Boatylab First Light / wave draw-on then flow')
parser.add_argument('--config', type=Path, default=P/'config.json')
parser.add_argument('--output', type=Path, default=P/'output'/'boatylab-wave-flow.mp4')
parser.add_argument('--preview', action='store_true', help='1080p / 60 fps quick preview')
parser.add_argument('--frame', type=float, help='Render one frame at the given time in seconds, as PNG')
parser.add_argument('--start', type=int, default=0, help='First frame, inclusive')
parser.add_argument('--stop', type=int, help='Last frame, exclusive')
args=parser.parse_args()
C=json.loads(args.config.read_text(encoding='utf-8'))
W,H=(1920,1080) if args.preview else (C['width'],C['height'])
fps=60 if args.preview else C['fps']; dur=C['duration']
assert W*9==H*16 and W%2==0 and H%2==0, 'Use even 16:9 dimensions'
K=W/1920.0
args.output=args.output.resolve(); args.output.parent.mkdir(parents=True,exist_ok=True)
cv2.setNumThreads(2)
root=ET.parse(P/'assets'/'boatylab-rebuilt-white.svg').getroot(); paths={p.attrib['id']:p.attrib['d'] for p in root.iter() if p.tag.endswith('path') and 'id' in p.attrib}
VX,VY,VW,VH=331,225,1517,361
def mask(ids):
    ps=''.join('<path d="'+paths[k]+'"/>' for k in ids)
    if ids == ['a-hull']:
        left,right=C['wave_left'],C['wave_right']
        ps=f'<g transform="translate({left} 0) scale({(right-left)/184} 1) translate(-786 0)">'+ps+'</g>'
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VX} {VY} {VW} {VH}" width="{VW*2}" height="{VH*2}"><g fill="white" fill-rule="evenodd">{ps}</g></svg>'
    return np.array(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert('RGBA'))[:,:,3]
letters=mask([k for k in paths if k not in ('a-sail','a-hull')]); sail=mask(['a-sail']); hull=mask(['a-hull'])
xx,yy=np.meshgrid(np.linspace(-1,1,W,dtype=np.float32),np.linspace(-1,1,H,dtype=np.float32)); f=np.exp(-2.8*(xx**2+yy**2)); bg=np.stack([a+b*f for a,b in zip(C['background_edge'],C['background_lift'])],-1).astype(np.uint8); del xx,yy,f
RX,RY,RW,RH=0,0,W,H
ax,ay=868.75,399.5; sf=C['final_scale']; finalx=960+(ax-(VX+VW/2))*sf; finaly=540+(ay-(VY+VH/2))*sf
def sm(x):
    x=np.clip(x,0,1); return x*x*x*(10+x*(-15+6*x))
def r(t,a,b):return float(sm((t-a)/(b-a)))
def warp(src,sx,sy,cx,cy,anchorx=ax,anchory=ay):
    m=np.float32([[sx*K/2,0,K*(cx+(VX-anchorx)*sx)-RX],[0,sy*K/2,K*(cy+(VY-anchory)*sy)-RY]])
    return cv2.warpAffine(src,m,(RW,RH),flags=cv2.INTER_LINEAR).astype(np.float32)/255
def bez(p0,p1,p2,p3,n=40):
    t=np.linspace(0,1,n,endpoint=False)[:,None]; return (1-t)**3*np.array(p0)+3*(1-t)**2*t*np.array(p1)+3*(1-t)*t*t*np.array(p2)+t**3*np.array(p3)
def Q(p0,p1,p2):return (p0,tuple(np.array(p0)+(np.array(p1)-p0)*2/3),tuple(np.array(p2)+(np.array(p1)-p2)*2/3),p2)
def line(a,b):return (a,a,b,b)
end=[((786,482),(825,497),(872,449),(909,449)),((909,449),(934,446),(955,454),(970,466)),line((970,466),(970,477)),Q((970,477),(970,493),(954,493)),line((954,493),(827,493)),((827,493),(808,493),(797,489),(786,482))]
start=[((700,479),(767,507),(833,438),(905,447)),((905,447),(963,448),(1002,464),(1040,480)),line((1040,480),(1040,480)),((1040,480),(1000,468),(963,458),(905,457)),((905,457),(846,447),(800,511),(747,494)),((747,494),(725,489),(711,483),(700,479))]
end=np.array(end,float); end[:,:,0]=C['wave_left']+(end[:,:,0]-786)*((C['wave_right']-C['wave_left'])/184); start=np.array(start,float)
def blend(out,alpha,color):
    out*=1-alpha[:,:,None]; out+=alpha[:,:,None]*color

def render(t):
    global RX,RY,RW,RH,X,Y,base
    depart=r(t,*C['depart']); intro=r(t,*C['intro']); grow=r(t,*C['sail_reveal']); q=r(t,*C['wave_morph'])
    s=C['initial_scale']+(sf-C['initial_scale'])*depart; cx=960+(finalx-960)*depart; cy=528+(finaly-528)*depart
    lo,hi=(345,1834) if t>C['depart'][0] else (690,1050)
    xmin=max(0,int(K*(cx+(lo-ax)*s))-18); xmax=min(W,int(K*(cx+(hi-ax)*s))+18)
    ymin=max(0,int(K*(cy+(235-ay)*s))-24); ymax=min(H,int(K*(cy+(575-ay)*s))+24)
    RX,RY,RW,RH=xmin,ymin,xmax-xmin,ymax-ymin
    X=(np.arange(RW,dtype=np.float32)[None,:]+RX)/K; Y=(np.arange(RH,dtype=np.float32)[:,None]+RY)/K
    base=bg[RY:RY+RH,RX:RX+RW].astype(np.float32)
    a=(X-cx)/s+ax; b=(Y-cy)/s+ay; y=np.clip((b-245)/321,0,1)
    pearl=np.stack([a+(b-a)*y for a,b in zip(C['pearl_top'],C['pearl_bottom'])],-1)
    out=base.copy()
    if t>C['depart'][0]:
        L=warp(letters,s,s,cx,cy); distance=np.maximum(0,767.5-a)+np.maximum(0,a-970)
        u=np.where(a<ax,distance/430,distance/880)
        vis=sm((r(t,*C['letters_sweep'])*1.49-u+.10)/.49)*r(t,*C['letters_opacity'])
        if t<C['letters_sweep'][1]+.01:
            blur=cv2.GaussianBlur(L,(0,0),(4.2*(1-depart)+.7)*K/2)
            L=L*(.35+.65*depart)+blur*(.65*(1-depart))
        blend(out,L*vis,pearl)
    if grow>0:
        # Preserve the original sail geometry at every frame; only reveal and translate.
        lift=-C['sail_lift']*np.sin(np.pi*grow)**2
        S=warp(sail,s,s,cx,cy+lift*s)
        field=np.clip((470-b+0.22*(a-810))/205,0,1)
        reveal=sm((grow*1.52-field+.04)/.48)
        reveal=(.14*grow+.86*reveal)*r(t,*C['sail_opacity'])
        blend(out,S*reveal,pearl)
    if q>=.99999: A=warp(hull,s,s,cx,cy)
    else:
        seg=start*(1-q)+end*q
        seg[:,:,1]+=(1-q)*C['wave_ripple']*np.sin((seg[:,:,0]-700)/340*2*np.pi-t*7.0)
        poly=np.vstack([bez(*i) for i in seg]); poly=K*((poly-[ax,ay])*s+[cx,cy])-[RX,RY]
        m=np.zeros((RH,RW),np.uint8); cv2.fillPoly(m,[np.int32(np.rint(poly*16))],255,cv2.LINE_AA,shift=4); A=m.astype(np.float32)/255
    wy=np.clip((b-449)/44,0,1); blue=np.stack([a+(b-a)*wy for a,b in zip(C['wave_top'],C['wave_bottom'])],-1)
    blend(out,A*intro,blue)
    frame=bg.copy(); frame[RY:RY+RH,RX:RX+RW]=np.uint8(np.clip(out+.5,0,255)); return frame
# The original fixed curve is drawn first, exactly as in the draw-on version.
# In the last second its wave phase starts flowing to the right. Width, taper,
# color and line weight stay fixed. The wordmark is a stationary, clean base.
# All coordinates use the same 1920x1080 reference space as the original intro.
_wake_field=None
_wake_geometry=None
def fixed_wake_field():
    """Cache a fixed alpha field and distance along the curve at this resolution."""
    global _wake_field,_wake_geometry
    if _wake_field is not None:return _wake_field
    center=C['wake_center_x']; half=C['wake_half_width']
    margin=7*max(C['wake_core'],C['wake_glow'])+2
    x0=max(0,int(np.floor((center-half-2)*K)))
    x1=min(W,int(np.ceil((center+half+2)*K))+1)
    y0=max(0,int(np.floor((C['wake_y']-abs(C['wake_height'])-margin)*K)))
    y1=min(H,int(np.ceil((C['wake_y']+abs(C['wake_height'])+margin)*K))+1)
    x=np.arange(x0,x1,dtype=np.float32)[None,:]/K
    y=np.arange(y0,y1,dtype=np.float32)[:,None]/K
    z=(x-center)/half
    envelope=np.maximum(0,1-z*z)**1.25
    shape=np.cos(2*np.pi*z)*.65+np.cos(np.pi*z)*.35
    crest=C['wake_y']-C['wake_height']*shape
    d=y-crest
    core=np.exp(-.5*(d/C['wake_core'])**2)
    glow=np.exp(-.5*(d/C['wake_glow'])**2)
    alpha=C['wake_final_strength']*envelope*(.72*core+.17*glow)

    # Measure the fixed curve once. Equal progress means equal travelled length.
    curve_x=np.linspace(center-half,center+half,16385)
    curve_z=(curve_x-center)/half
    curve_y=C['wake_y']-C['wake_height']*(.65*np.cos(2*np.pi*curve_z)+.35*np.cos(np.pi*curve_z))
    distance=np.r_[0,np.cumsum(np.hypot(np.diff(curve_x),np.diff(curve_y)))]
    along=np.interp(x[0],curve_x,distance).astype(np.float32)[None,:]
    _wake_field=(x0,y0,x1,y1,alpha,along,float(distance[-1]))
    _wake_geometry=(y,z,envelope,crest)
    return _wake_field

def flow_distance(t):
    """Travel in reference pixels with a smooth acceleration from rest.

    Integrating the quintic speed ramp makes position, speed and acceleration
    continuous at both ends of the ramp. Motion continues past the video end.
    """
    start=max(C['wake_flow_start'],C['wake_start']+C['wake_duration'])
    elapsed=max(0.0,float(t)-start)
    if elapsed<=0:return 0.0
    ramp=max(float(C['wake_flow_ramp']),1e-6)
    speed=float(C['wake_flow_speed'])
    if elapsed<ramp:
        u=elapsed/ramp
        return speed*ramp*(u**6-3*u**5+2.5*u**4)
    return speed*(elapsed-ramp/2)

def flowing_wake_alpha(t,static_alpha):
    """Advance the wave crest while keeping the broad base and tips anchored."""
    distance=flow_distance(t)
    if distance==0:return static_alpha
    y,z,envelope,crest=_wake_geometry
    phase=2*np.pi*distance/C['wake_half_width']
    strength=float(np.clip(C['wake_flow_strength'],0,1))
    # Only the travelling component changes phase. The broad .35*cos(pi*z)
    # component remains in place, keeping the composition balanced.
    shift=-C['wake_height']*.65*(np.cos(2*np.pi*z-phase)-np.cos(2*np.pi*z))
    moving_crest=crest+strength*envelope*shift
    d=y-moving_crest
    core=np.exp(-.5*(d/C['wake_core'])**2)
    glow=np.exp(-.5*(d/C['wake_glow'])**2)
    return C['wake_final_strength']*envelope*(.72*core+.17*glow)

def wake(frame,t):
    """Draw the full lower wave, pause, then let it flow continuously."""
    elapsed=t-C['wake_start']; duration=C['wake_duration']
    if elapsed<=0:return frame
    u=float(np.clip(elapsed/duration,0,1))
    x0,y0,x1,y1,alpha,along,total=fixed_wake_field()
    alpha=flowing_wake_alpha(t,alpha)
    patch=frame[y0:y1,x0:x1].astype(np.float32)
    if u>=1:
        reveal=1.0
    else:
        feather=max(float(C['wake_draw_feather']),.5/K)
        head=float(sm(u))*(total+2*feather)-feather
        reveal=sm((head-along+feather)/(2*feather))
    dark=np.clip((48-patch.max(axis=2))/30,0,1)
    color=np.array(C['wake_color'],np.float32)
    blend(patch,np.clip(alpha*dark*reveal,0,1),color)
    out=frame.copy();out[y0:y1,x0:x1]=np.uint8(np.clip(patch+.5,0,255));return out

# Render at continuous timestamps; never interpolate already encoded frames.
if args.frame is not None:
    Image.fromarray(wake(render(min(args.frame,C['hold_time'])),args.frame)).save(args.output)
    print(args.output)
    sys.exit(0)
if not shutil.which('ffmpeg'):
    parser.error('FFmpeg must be installed and available on PATH')
startframe=args.start
stopframe=args.stop if args.stop is not None else round(dur*fps)
if not 0<=startframe<stopframe<=round(dur*fps):
    parser.error('Invalid frame range')
level='4.2' if W<=1920 and H<=1080 and fps<=60 else '6.0'
cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-threads',str(C['threads']),'-preset',C['preset'],'-crf',str(C['crf']),'-profile:v','high','-level:v',level,'-pix_fmt','yuv420p','-movflags','+faststart',str(args.output)]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
# The original master holds its final rendered frame from 202/120 seconds.
hold=C['hold_time']; cached=None
try:
    for i in range(startframe,stopframe):
        t=min(i/fps,hold)
        if t>=hold:
            if cached is None: cached=render(hold)
            f=wake(cached,i/fps)
        else: f=render(t)
        proc.stdin.write(f.tobytes())
        if i%30==0: print(f'{i}/{stopframe}',flush=True)
finally:
    proc.stdin.close()
    status=proc.wait()
if status: raise SystemExit(status)
print(args.output)
