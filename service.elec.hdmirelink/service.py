import sys,time,subprocess,fcntl
from pathlib import Path
import xbmc,xbmcaddon,xbmcgui,xbmcvfs
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from policy import Guard,discover,read,sample
addon=xbmcaddon.Addon()
manual=Path('/run/elec-hdmi-manual')
logfile=Path(xbmcvfs.translatePath('special://logpath/kodi.log'))
def log(msg):
    xbmc.log('ELEC-Relink '+str(msg),xbmc.LOGINFO)
def notify(msg):
    xbmcgui.Dialog().notification('HDMI Relink',msg)
class Monitor(xbmc.Monitor):
    woke=ended=False
    def onNotification(self,sender,method,data):
        if method=='System.OnWake':self.woke=True
        if method=='Player.OnStop':self.ended=True
def main():
    if 'libreelec' not in read(Path('/etc/os-release')).lower() or not Path('/usr/bin/python3').exists():return
    lock=open('/run/elec-hdmi-relink.lock','a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    mon=Monitor()
    guard=Guard()
    manual.unlink(missing_ok=True)
    st=logfile.stat()
    ino,pos=st.st_ino,st.st_size
    carry=b''
    offset=time.clock_gettime(7)-time.monotonic()
    baseline=''
    probe_at=0
    last_port=None
    worker=['/usr/bin/python3','-IB',str(root/'worker.py')]
    log('1.0.2 monitoring Intel HDMI')
    while not mon.waitForAbort(1):
        try:
            t=time.monotonic()
            diff=time.clock_gettime(7)-t
            wake=mon.woke or diff-offset>3
            ended=mon.ended
            mon.woke=mon.ended=False
            offset=diff
            st=logfile.stat()
            if ino!=st.st_ino or pos>st.st_size:
                ino,pos,carry=st.st_ino,0,b''
            hits=0
            if st.st_size>pos:
                with logfile.open('rb') as f:
                    f.seek(max(pos,st.st_size-131072))
                    lines=(carry+f.read(131072)).split(b'\n')
                    carry=lines.pop()[-512:]
                    pos=f.tell()
                hits=sum(b'CDRMAtomic::DrmAtomicCommit' in x and b'commit failed' in x for x in lines)
            ask=manual.exists()
            if ask:manual.unlink(missing_ok=True)
            auto=addon.getSettingBool('auto')
            delay=max(3,min(20,int(addon.getSetting('delay') or 6)))
            port,why=discover()
            online=port is not None
            if online and last_port!=port:
                guard=Guard()
                last_port=port
                probe_at=0
                baseline=''
            playing=xbmc.Player().isPlaying()
            signal=sample(port) if online and not playing and (auto or ask) else ('','',None,None,())
            if online and not playing and (auto or ask):
                if signal[1] in ('1920x1080@60','3840x2160@60') and baseline and baseline!=port.name+'='+signal[1]:
                    baseline=''
                    probe_at=0
                if ask or (not baseline and t>=probe_at):
                    probe_at=t+60
                    probe=subprocess.run(worker+['--probe'],capture_output=True,text=True,timeout=15)
                    if probe.returncode==0 and probe.stdout.startswith('READY '):
                        baseline=probe.stdout.split()[1]
                        log(probe.stdout.strip())
                    else:
                        baseline=''
                        if ask:notify(probe.stdout.strip()[:100] or '檢測失敗')
                        if addon.getSettingBool('debug'):log(probe.stdout.strip()[:160])
                        continue
            reason=guard.tick(t,online,playing,auto,delay,hits,signal,wake,ask,ended)
            if addon.getSettingBool('debug') and (wake or hits or ask or ended or guard.pending):
                log('signal=%s errors=%d pending=%s'%(signal,hits,guard.pending))
            if not reason:
                if ask:notify('播放中、等待冷卻或 HDMI 未連接')
                continue
            if reason.startswith('verify:'):
                log(reason+' '+str(signal))
                continue
            if not baseline:
                log('skip until compatible desktop is confirmed')
                continue
            if xbmc.Player().isPlaying() or Path('/storage/.config/sleep.d/95-nuc11-hdmi-relink.power').exists():
                log('skip playback or legacy hook')
                if ask:notify('播放中或舊服務仍在，已跳過')
                continue
            log('trigger '+reason)
            guard.submitted(t,False)
            result=subprocess.run(worker+['--recover',baseline],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=60)
            log(result.stdout.strip()[-500:])
            if reason=='manual':notify(result.stdout.strip().splitlines()[-1][:100] if result.stdout else '請查看日誌')
            guard.submitted(time.monotonic(),addon.getSettingBool('retry') and not reason.startswith(('retry','manual')) and 'Starting HDMI' in result.stdout)
        except Exception as e:
            log('monitor '+type(e).__name__)
            if mon.waitForAbort(5):break
main()
