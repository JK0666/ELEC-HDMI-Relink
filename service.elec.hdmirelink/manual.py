import subprocess,sys,os
from pathlib import Path
import xbmcgui,xbmcaddon
title='ELEC HDMI Relink'
dialog=xbmcgui.Dialog()
def main():
    choice=dialog.select(title,['兼容性檢查 / Compatibility check','手動重新握手 / Refresh HDMI','設定 / Settings'])
    if choice==2:
        xbmcaddon.Addon().openSettings()
        return
    if choice not in (0,1):return
    try:
        r=subprocess.run(['/usr/bin/python3','-IB',str(Path(__file__).with_name('worker.py')),'--probe'],capture_output=True,text=True,timeout=15)
        msg=r.stdout.strip() or '未能完成檢查，請確認 LibreELEC 及 Python 環境。'
        ok=r.returncode==0 and msg.startswith('READY ')
        if not ok or choice==0:
            dialog.ok(title,('接口檢查通過，未切換畫面。\n' if ok else '暫不切換。\n')+msg[:400])
            return
        if not dialog.yesno(title,msg+'\n重新握手會令畫面短暫變黑。現在執行？'):return
        import fcntl
        with open('/run/elec-hdmi-relink.lock','r') as lock:
            try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError:
                Path('/run/elec-hdmi-manual').touch()
                return
        dialog.ok(title,'監測服務未運行。')
    except (OSError,subprocess.TimeoutExpired,ImportError):
        dialog.ok(title,'無法執行檢查，請確認 LibreELEC、Python 及服務狀態。')
main()
