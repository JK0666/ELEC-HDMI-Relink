"""Intel HDMI link sampling. Unknown readings alone never trigger a mode change."""
from pathlib import Path
import re

def discover(root=Path('/sys/class/drm')):
    ports=[p.parent for p in root.glob('card*-*/status') if read(p)=='connected']
    if len(ports)!=1:return None,'需要單一已連接的 HDMI 顯示器 / Single display required'
    port=ports[0]
    if not re.fullmatch(r'card[0-9]+-HDMI-A-[0-9]+',port.name):
        return None,'此輸出不是 HDMI / HDMI required'
    card=port.name.split('-')[0]
    if read(root/card/'device/vendor').lower()!='0x8086':
        return None,'未辨識到 Intel 顯示卡 / Intel graphics required'
    return port,''

def connector(port):
    return port.name.split('-',1)[1]

def statefile(port):
    dev=read(port.parent/port.name.split('-')[0]/'dev')
    minor=dev.split(':')[-1]
    if not minor.isdigit():return None
    return Path('/sys/kernel/debug/dri')/minor/'state'

def read(p):
    try:
        return p.read_text().strip()
    except (OSError,UnicodeError):
        return ''

def mode(state,output='HDMI-A-1'):
    block=re.search(r'(?m)^connector\[\d+\]: '+re.escape(output)+r'\n\s*crtc=([^\n]+)',state)
    if not block:return ''
    pipe=block[1].strip()
    if pipe=='(null)':return 'inactive'
    crtc=re.search(r'(?m)^crtc\[\d+\]: '+re.escape(pipe)+r'\n((?:[ \t].*\n)*)',state)
    if not crtc:return ''
    active=re.search(r'(?m)^[ \t]*active=([01])[ \t]*$',crtc[1])
    if not active:return ''
    if active[1]=='0':return 'inactive'
    m=re.search(r'mode: "(\d+x\d+)": (\d+)',crtc[1])
    return '@'.join(m.groups()) if m else ''

def sample(port):
    output=connector(port)
    file=statefile(port)
    state=read(file) if file else ''
    color=re.search(r'(?m)^connector\[\d+\]: '+re.escape(output)+r'\n((?:[ \t].*\n)*)',state)
    color=tuple(re.findall(r'(?:max_requested_bpc|colorspace)=(\S+)',color[1])) if color else ()
    try:
        edid=(port/'edid').read_bytes()
        valid=len(edid)>=128 and edid.startswith(bytes.fromhex('00ffffffffffff00')) and sum(edid[:128])%256==0
    except (OSError,UnicodeError):
        valid=None
    elds=[read(p) for p in Path('/proc/asound').glob('card*/eld*')]
    elds=[v for v in elds if 'eld_valid' in v]
    audio=any(re.search(r'eld_valid\s+1',v) for v in elds) if elds else None
    return (read(port/'enabled'),mode(state,output),valid,audio,color)

class Guard:
    def __init__(self):
        self.desktop60=False
        self.prev=None
        self.online=None
        self.playing=False
        self.pending=None
        self.fail=None
        self.history=[]
        self.latched=False
        self.until=0
        self.retry=False
        self.verify=False
    def submitted(self,t,retry):
        self.until=t+90
        self.retry=retry
        self.verify=True
        self.pending=(t+4,'verify')
        self.prev=None
        self.history=[]
        self.fail=None
        self.latched=True
    def tick(self,t,online,playing,auto,delay,hits,signal,wake=False,manual=False,exit_event=False):
        reconnect=self.online is False and online
        stopped=self.playing and not playing
        changed=self.prev is not None and signal!=self.prev
        self.online,self.playing,self.prev=online,playing,signal
        if not online or playing or not auto:
            self.pending=self.fail=None
            self.history=[]
            self.verify=self.retry=self.latched=False
            if not online or playing or not manual:return
        if signal[1] in ('3840x2160@60','1920x1080@60'):
            self.desktop60=True
        if manual and t>=self.until:
            return 'manual'
        self.history=[x for x in self.history if t-x[0]<=3]
        self.history.append((t,min(10,hits)))
        drm=sum(n for _,n in self.history)>=10 and sum(n>0 for _,n in self.history)>=2
        if not any(n for _,n in self.history):self.latched=False
        event=('wake' if wake else 'reconnect' if reconnect else 'playback exit' if stopped or exit_event else 'signal change' if changed else None)
        if event=='signal change' and self.pending and self.pending[1]=='playback exit':
            event='playback exit'
        if event and not self.verify:
            self.pending=(t+delay,event)
            self.fail=None
        if drm and not self.latched and not self.pending:
            self.pending=(t+delay,'DRM')
            self.latched=True
        if not self.pending or t<self.pending[0]:return
        enabled,current,edid,audio,_=signal
        bad=('DRM' if drm else 'inactive' if enabled=='disabled' or current=='inactive'
             else 'EDID+ELD' if edid is False and audio is False
             else 'desktop 24Hz' if self.desktop60 and current in ('3840x2160@24','1920x1080@24') and self.pending[1] in ('playback exit','verify','retry') else None)
        if bad and self.fail!=bad:
            self.fail=bad
            return
        reason=self.pending[1]
        self.pending=self.fail=None
        if self.verify:
            self.verify=False
            if bad and self.retry and auto:
                self.pending=(self.until,'retry')
            self.retry=False
            return 'verify: '+(bad or ('no fault detected' if current else 'mode unavailable'))
        if not bad or t<self.until:return
        self.latched=True
        return reason+' / '+bad
