"""Bounded Windows installation metadata lookup; no recursive disk search."""
import os
from pathlib import Path
from functools import lru_cache
@lru_cache(maxsize=1)
def installations():
 if os.name!='nt':return []
 import winreg
 result=[]
 for hive in (winreg.HKEY_LOCAL_MACHINE,winreg.HKEY_CURRENT_USER):
  for prefix in (r'SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall',r'SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall'):
   try:root=winreg.OpenKey(hive,prefix)
   except OSError:continue
   with root:
    for i in range(winreg.QueryInfoKey(root)[0]):
     try:
      with winreg.OpenKey(root,winreg.EnumKey(root,i)) as key:
       def value(name):
        try:return winreg.QueryValueEx(key,name)[0]
        except OSError:return ''
       title=value('DisplayName')
       if not isinstance(title,str) or not any(s in title.lower() for s in ('wireshark','mqttx','yakit','ida ','phpstudy','vmware','ghidra','mosquitto','burp')):continue
       result.append({'title':title,'version':str(value('DisplayVersion')),'location':str(value('InstallLocation')),'icon':str(value('DisplayIcon'))})
     except OSError:continue
 return result

def candidates(name):
 match={'tshark':'wireshark','vmrun':'vmware','mqttx-cli':'mqttx','yak':'yakit','ghidra-headless':'ghidra'}.get(name,name)
 for row in installations():
  if match not in row['title'].lower():continue
  if row['location']:yield Path(row['location']),row['version']
  icon=row['icon'].rsplit(',',1)[0].strip('"')
  if icon:yield Path(icon).parent,row['version']
