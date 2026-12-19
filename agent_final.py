"""SkyAgent 3.0: bounded Windows helpers. All script bodies are static."""
import ctypes
import json
import os
import subprocess
import threading
from pathlib import Path

PS_PREFIX = "$ErrorActionPreference='Stop'; [Console]::InputEncoding=[Text.Encoding]::UTF8; [Console]::OutputEncoding=[Text.Encoding]::UTF8; "

def fixed_ps(script, payload=None, timeout=20):
    if os.name != 'nt':
        raise RuntimeError('Функция доступна только на Windows.')
    exe=Path(os.getenv('SystemRoot',r'C:\Windows'))/'System32'/'WindowsPowerShell'/'v1.0'/'powershell.exe'
    try:
        p=subprocess.run([str(exe),'-NoProfile','-NonInteractive','-Command',PS_PREFIX+script],
            input=json.dumps(payload or {},ensure_ascii=False).encode('utf-8'),
            capture_output=True,timeout=timeout,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    except subprocess.TimeoutExpired as e:
        raise RuntimeError('Windows не ответила вовремя. Действие не повторяется автоматически.') from e
    if p.returncode:
        raise RuntimeError(p.stderr.decode('utf-8','replace')[-800:] or 'Ошибка Windows.')
    try: return json.loads(p.stdout.decode('utf-8-sig'))
    except ValueError as e: raise RuntimeError('Неизвестный ответ Windows.') from e

UIA_SCRIPT = r'''
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
$p=[Console]::In.ReadToEnd() | ConvertFrom-Json
$root=[System.Windows.Automation.AutomationElement]::FromHandle([IntPtr][long]$p.hwnd)
if($null -eq $root -or $root.Current.ProcessId -ne [int]$p.pid){throw 'Window identity changed'}
$walker=[System.Windows.Automation.TreeWalker]::ControlViewWalker
$q=New-Object 'System.Collections.Generic.Queue[System.Windows.Automation.AutomationElement]'
$q.Enqueue($root); $rows=New-Object 'System.Collections.Generic.List[object]'; $visits=0
while($q.Count -gt 0 -and $visits -lt 250 -and $rows.Count -lt 60){
  $e=$q.Dequeue(); $visits++
  try {
    $c=$e.Current
    if($c.ProcessId -eq [int]$p.pid -and $c.IsEnabled -and -not $c.IsOffscreen -and -not $c.IsPassword){
      $kind=$c.ControlType.ProgrammaticName
      if($kind -in @('ControlType.Button','ControlType.MenuItem','ControlType.Hyperlink','ControlType.TabItem')){
        $rid=($e.GetRuntimeId() -join ',')
        $pattern=$null
        $can=$e.TryGetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern,[ref]$pattern)
        if($can -and $c.Name -and $rid){
          $name=[string]$c.Name; if($name.Length -gt 120){$name=$name.Substring(0,120)}
          $item=[ordered]@{rid=$rid; name=$name; kind=$kind}
          if($p.invoke -and $rid -eq [string]$p.rid){
            if($name -cne [string]$p.name -or $kind -cne [string]$p.kind){throw 'Control identity changed'}
            $pattern.Invoke()
            @{invoked=$true} | ConvertTo-Json -Compress
            exit 0
          }
          $rows.Add($item)
        }
      }
    }
    $child=$walker.GetFirstChild($e); $n=0
    while($null -ne $child -and $n -lt 60 -and $q.Count -lt 250){$q.Enqueue($child);$child=$walker.GetNextSibling($child);$n++}
  } catch {
    if($p.invoke -and $null -ne $rid -and $rid -eq [string]$p.rid){throw}
  }
}
if($p.invoke){throw 'Confirmed control no longer available'}
ConvertTo-Json -InputObject @($rows.ToArray()) -Compress -Depth 4
'''
def ui_elements(target):
    result=fixed_ps(UIA_SCRIPT,{'hwnd':target['hwnd'],'pid':target['pid']},12)
    if not isinstance(result,list): raise RuntimeError('Некорректный список элементов.')
    return [x for x in result if isinstance(x,dict) and all(isinstance(x.get(k),str) for k in ('rid','name','kind'))][:60]

def control_at(target,index):
    rows=target.get('uia',[]) if target else []
    if type(index) is not int or not 0<=index<len(rows):
        raise ValueError('Элемент отсутствует в свежем снимке.')
    return rows[index]

def invoke_control(target,index):
    item=control_at(target,index)
    result=fixed_ps(UIA_SCRIPT,{'hwnd':target['hwnd'],'pid':target['pid'],'invoke':True,**item},12)
    if not isinstance(result,dict) or result.get('invoked') is not True:
        raise RuntimeError('Windows не подтвердила вызов элемента.')
    return 'Элемент UI Automation вызван. Итог интерфейса ещё не проверен.'

VOICE_SCRIPT = r'''
Add-Type -AssemblyName System.Speech
$ri=[System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers() | Where-Object {$_.Culture.Name -like 'ru*'} | Select-Object -First 1
if(-not $ri){throw 'Russian offline SAPI recognizer not installed; use Win+H or install Russian speech recognition in Windows.'}
$r=New-Object System.Speech.Recognition.SpeechRecognitionEngine($ri)
try {
  $r.LoadGrammar((New-Object System.Speech.Recognition.DictationGrammar))
  $r.SetInputToDefaultAudioDevice()
  $r.InitialSilenceTimeout=[TimeSpan]::FromSeconds(6)
  $r.EndSilenceTimeout=[TimeSpan]::FromSeconds(1)
  $r.BabbleTimeout=[TimeSpan]::FromSeconds(4)
  $v=$r.Recognize([TimeSpan]::FromSeconds(15))
  if($v){@{text=$v.Text;confidence=$v.Confidence} | ConvertTo-Json -Compress}
  else {@{text='';confidence=0} | ConvertTo-Json -Compress}
} finally {$r.Dispose()}
'''
def offline_dictation():
    data=fixed_ps(VOICE_SCRIPT,timeout=25)
    if not isinstance(data,dict) or not isinstance(data.get('text'),str):
        raise RuntimeError('Распознавание не вернуло текст.')
    return data['text'][:4000]

def hotkey_thread(events, stop):
    """Register Ctrl+Alt+Space on a dedicated message queue; never execute actions."""
    if os.name!='nt': return
    from ctypes import wintypes as w
    u=ctypes.windll.user32
    u.RegisterHotKey.argtypes=[w.HWND,ctypes.c_int,w.UINT,w.UINT]
    u.PeekMessageW.argtypes=[ctypes.POINTER(w.MSG),w.HWND,w.UINT,w.UINT,w.UINT]
    if not u.RegisterHotKey(None,701,0x4000|0x0001|0x0002,0x20):
        events.put((-1,'notice','Горячая клавиша Ctrl+Alt+Space занята.'))
        return
    try:
        msg=w.MSG()
        while not stop.wait(.08):
            while u.PeekMessageW(ctypes.byref(msg),None,0,0,1):
                if msg.message==0x0312: events.put((-1,'hotkey',None))
    finally: u.UnregisterHotKey(None,701)
