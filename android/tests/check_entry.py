#!/usr/bin/env python3
"""Host-only Android entry contract; never an APK build or device acceptance."""
from pathlib import Path
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
MAIN = ROOT / 'android/app/src/main'
JAVA = MAIN / 'java/com/frica/banyu'
TEST = ROOT / 'android/app/src/androidTest/java/com/frica/banyu'

def require(value, message):
    if not value:
        raise AssertionError(message)

# Compile the actual dependency-free production class and the exact updater base method.
entry = JAVA / 'GameEntry.java'
updater = (JAVA / 'ApkUpdater.java').read_text(encoding='utf-8')
method = re.search(r'static String updateBase\(boolean debug\)\s*\{\s*return GameEntry\.startUrl\(debug\)\s*\+\s*"downloads/";\s*\}', updater)
require(method is not None, 'Updater base contract changed; inspect native security tests')
shell = (TEST / 'AndroidShellTest.java').read_text(encoding='utf-8')
body = shell.split('public void fixedEntryAndStrictNavigation(){', 1)[1].split('assertTrue(android.security.NetworkSecurityPolicy', 1)[0]
require('GameEntry.startUrl(false)' in body and 'GameEntry.allowed(s,false)' in body, 'Missing instrumentation URL assertions')
updater_test = (TEST / 'ApkUpdaterTest.java').read_text(encoding='utf-8')
base_assertions = re.findall(r'assertEquals\("[^"\n]+",ApkUpdater\.updateBase\((?:true|false)\)\);', updater_test)
require(len(base_assertions) == 2, 'Expected two updater base assertions')
probe = '''package com.frica.banyu;
class EntryProbe {
 static int count;
 static void assertTrue(String s, boolean b){if(!b)throw new AssertionError(s);count++;}
 static void assertTrue(boolean b){assertTrue("boolean",b);}
 static void assertFalse(String s, boolean b){assertTrue(s,!b);}
 static void assertFalse(boolean b){assertFalse("boolean",b);}
 static void assertEquals(String a,String b){assertTrue(a+" != "+b,a.equals(b));}
 ''' + method.group(0) + '''
 public static void main(String[] args){
''' + body + '\n' + '\n'.join(x.replace('ApkUpdater.updateBase','updateBase') for x in base_assertions) + '''
 assertEquals("https://www.frica01.cn/banyu/",GameEntry.startUrl(false));
 assertFalse(GameEntry.allowed("https://www.frica01.com/banyu/",false));
 assertFalse(GameEntry.allowed("https://www.frica01.cn:0443/banyu/",false));
 assertFalse(GameEntry.allowed("https://www.frica01.cn./banyu/",false));
 assertFalse(GameEntry.allowed("https://www.frica01.cn/banyu/downloads/",false));
 System.out.println("PASS "+count+" actual Java entry/updater-base assertions");
 }
}
'''
with tempfile.TemporaryDirectory() as directory:
    p = Path(directory) / 'EntryProbe.java'
    p.write_text(probe, encoding='utf-8')
    subprocess.run(['javac','--release','17','-d',directory,str(entry),str(p)],check=True)
    subprocess.run(['java','-cp',directory,'com.frica.banyu.EntryProbe'],check=True)
prod = ET.parse(MAIN / 'res/xml/network_security_config.xml').getroot()
require(prod.tag == 'network-security-config' and len(prod)==1 and prod[0].tag=='base-config' and prod[0].attrib=={'cleartextTrafficPermitted':'false'} and len(prod[0])==0,'Production must deny cleartext without custom trust or exceptions')
debug = ET.parse(ROOT / 'android/app/src/debug/res/xml/network_security_config.xml').getroot()
require(debug.tag=='network-security-config' and len(debug)==2 and debug[0].tag=='base-config' and debug[0].attrib=={'cleartextTrafficPermitted':'false'} and len(debug[0])==0 and debug[1].tag=='domain-config' and debug[1].attrib=={'cleartextTrafficPermitted':'true'} and len(debug[1])==1 and debug[1][0].tag=='domain' and debug[1][0].attrib=={'includeSubdomains':'false'} and debug[1][0].text=='10.0.2.2' and len(debug[1][0])==0,'Debug exception must remain isolated')
print('PASS production/debug network security XML; no device, TLS, signature or FULL claim')
