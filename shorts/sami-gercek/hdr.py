import re,base64,os,numpy as np
os.environ["OPENCV_IO_ENABLE_OPENEXR"]="1"
import cv2, OpenEXR
D='node_modules/@pmndrs/assets/hdri/'; os.makedirs('hdr',exist_ok=True); sat=[]
def persp(e,yaw,pitch,fov,w,h):
    H,W=e.shape[:2]; f=.5*h/np.tan(np.radians(fov)/2); x,y=np.meshgrid(np.arange(w)-w/2,np.arange(h)-h/2); d=np.stack([x,-y,np.full_like(x,f)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); p=np.radians(pitch); Y=d[...,1]*np.cos(p)+d[...,2]*np.sin(p); Z=-d[...,1]*np.sin(p)+d[...,2]*np.cos(p); lon=np.arctan2(d[...,0],Z)+np.radians(yaw); lat=np.arcsin(np.clip(Y,-1,1)); return cv2.remap(e,((lon/(2*np.pi)+.5)%1*W).astype(np.float32),((.5-lat/np.pi)*H).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
for n in ['apartment','lobby','hall','lab','workshop','city','park','esplanade','bridge','night','warehouse','venice']:
    s=open(D+n+'.exr.js').read(); b=re.search(r'base64,([A-Za-z0-9+/=]+)',s).group(1); open(f'hdr/{n}.exr','wb').write(base64.b64decode(b)); ch=OpenEXR.File(f'hdr/{n}.exr').channels(); k=ch.get('RGB') or ch.get('RGBA'); e=np.ascontiguousarray((k.pixels[...,:3] if k else np.stack([ch[c].pixels for c in 'RGB'],-1))[...,::-1].astype(np.float32)); np.save(f'hdr/{n}.npy',e); print(n,e.shape)
    r=[]
    for yaw in range(0,360,60): v=np.clip(persp(e,yaw,0,60,180,240),0,None); v=v/(np.percentile(v,85)+1e-6)*.75; r.append((np.clip(v/(1+v*.25),0,1)**(1/2.2)*255).astype(np.uint8))
    r=np.hstack(r); cv2.putText(r,n,(5,20),0,.6,(0,255,255),2); sat.append(r)
cv2.imwrite('hdr.png',np.vstack([np.hstack(sat[i:i+2]) for i in range(0,12,2)]))
