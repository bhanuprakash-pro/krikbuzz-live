"""Offline backup restore. Stop ALL server instances before running."""
import argparse,sqlite3,os,shutil,time
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('backup',type=Path);p.add_argument('--target',type=Path,default=Path(__file__).parent/'krikbuzz_final.db');p.add_argument('--confirm-stopped',action='store_true');a=p.parse_args()
if not a.confirm_stopped:p.error('Stop all server instances first and pass --confirm-stopped.')
src=a.backup.resolve();dst=a.target.resolve()
if src==dst or not src.is_file():p.error('Choose a different existing backup file.')
with sqlite3.connect(src.as_uri()+'?mode=ro',uri=True) as c:
 if c.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise SystemExit('Backup failed integrity check')
 tables={r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
 if not {'state','users','controls','delivery_index','schedule','brackets','app_meta'}<=tables:raise SystemExit('Not a V4.1 Final database backup')
 if c.execute("SELECT value FROM app_meta WHERE key='edition'").fetchone() != ('international-final-1',):raise SystemExit('Wrong database edition')
 if dst.exists():
  old=dst.with_name(dst.name+'.before_restore_'+str(int(time.time()))+'.db')
  with sqlite3.connect(dst) as active,sqlite3.connect(old) as saved:active.backup(saved)
  print('Previous database backed up:',old)
 tmp=dst.with_name(dst.name+'.restore_tmp')
 with sqlite3.connect(tmp) as output:c.backup(output)
 for name in (str(dst)+'-wal',str(dst)+'-shm'):
  if os.path.exists(name):os.unlink(name)
 os.replace(tmp,dst)
print('Restored',dst)
