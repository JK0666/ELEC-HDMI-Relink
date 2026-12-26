#!/usr/bin/python3
"""Restore the Intel desktop HDMI link through Kodi's display settings."""

import concurrent.futures
import json
from pathlib import Path
import socket
import subprocess
import sys
import time

import shutil
sys.path.insert(0,str(Path(__file__).resolve().parent))
from policy import discover,connector,sample,read
SETTING = "videoscreen.screenmode"
DESKTOP = "DESKTOP"



def rpc(method, params=None, timeout=2):
    request = {"jsonrpc": "2.0", "method": method, "params": params or {}, "id": 1}
    deadline = time.monotonic() + timeout
    with socket.create_connection(("127.0.0.1", 9090), timeout=2) as connection:
        connection.sendall(json.dumps(request).encode())
        data = bytearray()
        while len(data) < 262144:
            connection.settimeout(max(0.001, deadline - time.monotonic()))
            chunk = connection.recv(8192)
            if not chunk:
                break
            data.extend(chunk)
            try:
                response = json.loads(data)
            except ValueError:
                continue
            if "error" in response:
                raise RuntimeError(response["error"])
            return response["result"]
    raise RuntimeError("Incomplete Kodi JSON-RPC response")


def log(message):
    print(message, flush=True)


def journal(*arguments):
    return subprocess.check_output(
        ["journalctl", "-b", "-k", "--no-pager", "-q", *arguments],
        text=True, timeout=2,
    )


def press_choice(control):
    subprocess.run(
        ["kodi-send", "--host=127.0.0.1", f"--action=Control.Message({control},click,10100)"],
        check=True, timeout=2, stdout=subprocess.DEVNULL,
    )


def change_mode(value, expected_mode, choice):
    cursor = journal("-n", "1", "--show-cursor").rsplit("-- cursor: ", 1)[1].strip()
    params = {"setting": SETTING, "value": value}
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
        request = executor.submit(rpc, "Settings.SetSettingValue", params, 21)
        deadline = time.monotonic() + 5
        while not request.done() and time.monotonic() < deadline:
            if expected_mode in journal(f"--after-cursor={cursor}"):
                time.sleep(0.6)
                if not request.done():
                    press_choice(choice)
                break
            time.sleep(0.25)
        return request.result()


def screen_mode():
    return rpc("Settings.GetSettingValue", {"setting": SETTING})["value"]


def plan(port,signal,prior,options,events):
    name=connector(port)
    enabled,current,edid,audio,color=signal
    if prior:
        if prior not in (port.name+'=3840x2160@60',port.name+'=1920x1080@60'):
            raise ValueError('顯示接口已變更')
        desktop=prior.split('=')[1]
        if current not in (desktop,desktop.replace('@60','@24'),'inactive'):
            raise ValueError('輸出模式已變更')
    else:
        if enabled!='enabled' or current not in ('3840x2160@60','1920x1080@60'):
            raise ValueError('請使用 4K 或 1080p 60Hz 桌面 / 60 Hz desktop required')
        if not edid:raise ValueError('EDID 尚未就緒')
        desktop=current
    size=desktop.split('@')[0]
    w,h=map(int,size.split('x'))
    temp=f'{w:05d}{h:05d}024.00000pstd'
    # Kodi encodes 5-digit dimensions.
    if temp not in options:raise ValueError('缺少同解像度 24Hz 模式 / No matching 24 Hz mode')
    prefix=f'{name}] HDMI mode set: {size} at '
    if prefix+'60 Hz' not in events:raise ValueError('核心未提供相容 HDMI 紀錄 / Missing HDMI modeset record')
    return temp,prefix+'24 Hz',prefix+'60 Hz',port.name+'='+desktop

def main():
    if not any(line.strip().lower() in ('id=libreelec','id="libreelec"') for line in read(Path('/etc/os-release')).splitlines()):
        raise ValueError('需要 LibreELEC')
    if Path('/storage/.config/sleep.d/95-nuc11-hdmi-relink.power').exists():
        raise ValueError('偵測到舊版 Relink，避免重複執行')
    port,reason=discover()
    if not port:raise ValueError(reason)
    if not all(shutil.which(s) for s in ('journalctl','kodi-send')):
        raise ValueError('缺少 journalctl 或 kodi-send')
    if rpc('Player.GetActivePlayers'):raise ValueError('播放中，請停止播放後再檢查')
    if screen_mode()!=DESKTOP:raise ValueError('Kodi 顯示模式須為 DESKTOP')
    settings=rpc('Settings.GetSettings',{'filter':{'section':'system','category':'display'},'level':'expert'})['settings']
    options=[o['value'] for e in settings if e['id']==SETTING for o in e.get('options',[])]
    prior=sys.argv[2] if len(sys.argv)==3 and sys.argv[1]=='--recover' else ''
    signal=sample(port)
    events='\n'.join(line for line in journal('-n','6000').splitlines() if 'HDMI mode set:' in line)
    TEMP_MODE,short_mode,target,baseline=plan(port,signal,prior,options,events)
    cursor=journal('-n','1','--show-cursor').rsplit('-- cursor: ',1)[-1].strip()
    if not cursor or ' ' in cursor:raise ValueError('核心日誌無游標')
    if rpc('Player.GetActivePlayers') or screen_mode()!=DESKTOP or discover()[0]!=port:
        raise ValueError('播放或顯示狀態已改變')
    if sys.argv[1:]==['--probe']:
        log('READY '+baseline+' / 24Hz / EDID OK / ELD '+str(signal[3]))
        return
    if not prior:raise ValueError('請先執行檢測')
    log('Starting HDMI link reset '+baseline)
    try:
        # Choosing No in Kodi's own resolution dialog restores the old mode.
        # Kodi also reverts after 15 seconds if the click is missed.
        change_mode(TEMP_MODE, short_mode, 10)
    finally:
        if screen_mode() == TEMP_MODE:
            # The temporary mode was accepted before the cancellation. Restore
            # the original mode and confirm only after the matching modeset.
            log("Temporary mode was accepted; restoring original desktop")
            change_mode(DESKTOP, target, 11)
    events = journal(f"--after-cursor={cursor}")
    if screen_mode() != DESKTOP or short_mode not in events or target not in events:
        raise RuntimeError("The kernel did not confirm both HDMI modesets and desktop restore")
    log("HDMI modesets verified; Kodi returned to desktop")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, IndexError, TypeError, OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
        log(f"未通過 / HDMI check: {error}")
        sys.exit(1)
