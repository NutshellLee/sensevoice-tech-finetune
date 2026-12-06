# -*- coding: utf-8 -*-
import json, os, shutil, sys

# 多实例互斥
import time as _time, atexit as _atexit
_LOCK = r'D:\Study\asr-finetune\tmp\.work.lock'
def _acquire():
    for _ in range(7200):
        try:
            _fd = os.open(_LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(_fd, str(os.getpid()).encode()); os.close(_fd); return
        except FileExistsError:
            try:
                if _time.time() - os.path.getmtime(_LOCK) > 3 * 3600:
                    os.remove(_LOCK); continue
            except OSError:
                pass
            _time.sleep(1)
    raise SystemExit('lock timeout')
def _release():
    try:
        if os.path.exists(_LOCK): os.remove(_LOCK)
    except OSError:
        pass
_acquire(); _atexit.register(_release)

R = r'D:\Study\asr-finetune'
mpath = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R,'tmp','spellfix-map.json')
NEW = sys.argv[2] if len(sys.argv) > 2 else os.path.join(R,'02-tts','wav-spellfix-trim')
BAK = sys.argv[3] if len(sys.argv) > 3 else os.path.join(R,'tmp','spellfix-bak')
mp = json.load(open(mpath, encoding='utf-8'))
os.makedirs(BAK, exist_ok=True)
n_ok = n_miss = 0
for r in mp:
    new = os.path.join(NEW, r['key'] + '.wav')
    old = r['wav']
    if not (os.path.exists(new) and os.path.getsize(new) > 1000):
        n_miss += 1; continue
    if not os.path.exists(old):
        n_miss += 1; continue
    bak = os.path.join(BAK, r['key'] + '.wav')
    if not os.path.exists(bak):
        shutil.copy2(old, bak)
    shutil.copy2(new, old)
    n_ok += 1
print('replaced', n_ok, 'skipped', n_miss, 'of', len(mp))
