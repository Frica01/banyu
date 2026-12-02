"""Build, identify old service, back up & migrate database, replace fixed container."""
import subprocess as sp, pathlib, json, sys, os, datetime, time, sqlite3
from contextlib import closing
def out(*a):return sp.check_output(['docker',*a],text=True).strip()
def run(*a):sp.run(['docker',*a],check=True)

def container_state():
    raw=sp.check_output(['docker','inspect','--format','{{json .State}}','banyu-game'],text=True,timeout=10)
    return json.loads(raw)

def wait_healthy(read=container_state,timeout=120,interval=2,clock=time.monotonic,sleep=time.sleep):
    """Wait for Compose healthcheck, not merely `docker compose up` success."""
    deadline=clock()+timeout
    while True:
        state=read()
        status=state.get('Status','unknown')
        health=(state.get('Health') or {}).get('Status','missing')
        if status=='running' and health=='healthy':return
        if health=='unhealthy' or status in ('exited','dead','removing','paused'):
            raise RuntimeError(f'container={status}, health={health}')
        if health=='missing' and status=='running':raise RuntimeError('container has no healthcheck')
        left=deadline-clock()
        if left<=0:raise RuntimeError(f'healthcheck timeout: container={status}, health={health}')
        sleep(min(interval,left))

def select_source(old, volumes, explicit=None):
    """Never migrate a different volume from the recognized existing containers."""
    mounted={v for _,v,_ in old}
    if len(mounted)>1:raise RuntimeError('多个旧容器使用不同存档卷；请人工确认')
    if explicit and mounted and explicit not in mounted:
        raise RuntimeError('指定旧卷与现有伴屿容器的存档卷不一致')
    candidates=mounted or {v for v in volumes if v.startswith('banyu') and (v.endswith('_world') or v=='banyu-data')}
    if not explicit and len(candidates)>1:raise RuntimeError('多个存档卷，请设置 BANYU_OLD_VOLUME：'+', '.join(sorted(candidates)))
    source=explicit or next(iter(candidates),None)
    if source and source not in volumes:raise RuntimeError('旧卷不存在')
    if source and source!='banyu-data' and 'banyu-data' in volumes:raise RuntimeError('目标卷已存在；为避免覆盖请人工确认迁移')
    return source

def verify_backup(dest, require_db=False):
    """Check copied database before removing old containers. Never create a missing DB."""
    dest=pathlib.Path(dest);db=dest/'world.db'
    if not db.is_file():
        if require_db or any(dest.iterdir()):raise RuntimeError('备份缺少 world.db；停止升级以保护旧存档')
        return 0
    # The copied files may include WAL; inspect them, not the running source.
    with closing(sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True,timeout=5)) as conn:
        if conn.execute('PRAGMA integrity_check').fetchall()!=[('ok',)]:raise RuntimeError('备份数据库完整性校验失败')
        count=0
        for code,state in conn.execute('SELECT code,state FROM worlds'):
            if not isinstance(json.loads(state),dict):raise RuntimeError(f'存档格式异常：{code}')
            count+=1
    return count

def main():
    os.chdir(pathlib.Path(__file__).resolve().parent)
    ids=set(out('ps','-q','--filter','publish=8000').splitlines())
    fixed=out('ps','-aq','--filter','name=^/banyu-game$');ids.update(fixed.splitlines())
    old=[]
    for cid in ids:
        info=json.loads(out('inspect',cid))[0];labels=info['Config'].get('Labels') or {}
        if labels.get('com.docker.compose.service')!='game' or not labels.get('com.docker.compose.project','').startswith('banyu'):sys.exit('非伴屿容器占用端口或名称：'+cid)
        mounts=[m for m in info['Mounts'] if m['Destination']=='/data' and m['Type']=='volume']
        if len(mounts)!=1:sys.exit('无法识别存档卷：'+cid)
        old.append((cid,mounts[0]['Name'],info['State']['Running']))
    volumes=set(out('volume','ls','-q').splitlines())
    try:source=select_source(old,volumes,os.getenv('BANYU_OLD_VOLUME'))
    except RuntimeError as exc:sys.exit(str(exc))
    run('compose','build');stopped=[]
    try:
        for cid,_,running in old:
            if running:run('stop',cid);stopped.append(cid)
        if source:
            dest=(pathlib.Path('backups')/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')).resolve();dest.mkdir(parents=True)
            run('run','--rm','-v',source+':/source:ro','-v',str(dest)+':/backup','--entrypoint','sh','banyu:latest','-c','cp -a /source/. /backup/')
            count=verify_backup(dest,require_db=any(running for _,_,running in old))
            print(f'备份已校验：{dest}（{count} 个家园）',flush=True)
            if source!='banyu-data':
                run('volume','create','banyu-data');run('run','--rm','-v',source+':/source:ro','-v','banyu-data:/dest','--entrypoint','sh','banyu:latest','-c','cp -a /source/. /dest/')
    except BaseException:
        for cid in stopped:sp.run(['docker','start',cid])
        raise
    for cid,_,_ in old:run('rm','-f',cid)
    run('compose','up','-d','--remove-orphans')
    print('等待 banyu-game 健康检查（最长约 120 秒）...',flush=True)
    try:
        wait_healthy()
    except (RuntimeError, sp.SubprocessError, ValueError) as exc:
        print(f'部署未通过健康检查：{exc}。存档卷保留；请检查 docker compose logs --tail 100 game。',file=sys.stderr)
        return 1
    print('部署成功 | http://localhost:8000 | banyu-game | banyu-data',flush=True)
    return 0

if __name__=='__main__':
    sys.exit(main())
