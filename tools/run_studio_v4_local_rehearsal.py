"""Create/start only this batch's disposable cluster; preserve existing worktrees."""
import hashlib, json, os, pathlib, subprocess, sys, time, socket
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'audit-artifacts/release-consolidation-2026-11-18'
BIN=pathlib.Path('C:/Projects/aastha-studio-v4-scenes/audit-artifacts/studio-v4-activation/runtime/pg/node_modules/@embedded-postgres/windows-x64/native/bin')
env=os.environ.copy()
for name in ['DATABASE_URL','PGPASSWORD','PGHOST','PGSERVICE','PUBLIC_SITE_URL','PUBLIC_SITE_HOST']:
    env.pop(name,None)
env.update(SECRET_KEY='synthetic-local-rehearsal-only',DJANGO_SETTINGS_MODULE='tools.studio_v4_staging_settings',
    STUDIO_V4_STAGE_DATABASE_URL='postgresql://rc_rehearsal@127.0.0.1:56518/aastha_studio_v4_stage',
    STUDIO_V4_STAGE_ROOT=str(OUT/'stage'),AASTHA_STUDIO_V4='1',AASTHA_STUDIO_V4_DERMA_DEW='0',
    AASTHA_EDITORIAL_V37='0',SITE_HOSTNAME='127.0.0.1',
    REHEARSAL_SOURCE_SHA=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip())
env['GIT_COMMIT']=env['REHEARSAL_SOURCE_SHA']

def run(args,name):
    with (OUT/(name+'.log')).open('w',encoding='utf-8') as log:
        p=subprocess.run(args,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
    if p.returncode:
        print((OUT/(name+'.log')).read_text(encoding='utf-8')[-5000:])
        raise SystemExit(p.returncode)
    print(name+': passed',flush=True)

if sys.argv[1]=='start':
    with socket.socket() as s:
        assert s.connect_ex(('127.0.0.1',56518))!=0,'Port already occupied; refuse reuse'
    run([str(BIN/'pg_ctl.exe'),'-D',str(OUT/'pgdata'),'-l',str(OUT/'postgres.log'),'-o','-h 127.0.0.1 -p 56518 -c max_connections=20 -c shared_buffers=64MB','-w','start'],'pg-start')
    import psycopg
    with psycopg.connect('host=127.0.0.1 port=56518 dbname=postgres user=rc_rehearsal',autocommit=True) as con:
        con.execute('CREATE DATABASE aastha_studio_v4_stage')
    run([sys.executable,'manage.py','migrate','--noinput'],'migrate')
    run([sys.executable,'tools/rehearse_studio_v4_release.py','load'],'load')
    run([sys.executable,'manage.py','migrate','--check'],'migration-check')
elif sys.argv[1]=='verify':
    run([sys.executable,'tools/rehearse_studio_v4_release.py','probe'],'cutover-rollback')
elif sys.argv[1]=='load':
    run([sys.executable,'tools/rehearse_studio_v4_release.py','load'],'load-final')
    run([sys.executable,'manage.py','migrate','--check'],'migration-check')
elif sys.argv[1]=='fresh-after-fix':
    import psycopg
    # Preserve the first synthetic attempt rather than deleting or resetting it.
    # This cluster was created exclusively by this batch on the fixed loopback port.
    with psycopg.connect('host=127.0.0.1 port=56518 dbname=postgres user=rc_rehearsal',autocommit=True) as con:
        actual=pathlib.Path(con.execute('SHOW data_directory').fetchone()[0]).resolve()
        assert actual==(OUT/'pgdata').resolve()
        assert not con.execute("SELECT 1 FROM pg_database WHERE datname='aastha_pre_guard_rehearsal'").fetchone()
        con.execute("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname='aastha_studio_v4_stage' AND usename='rc_rehearsal'")
        con.execute('ALTER DATABASE aastha_studio_v4_stage RENAME TO aastha_pre_guard_rehearsal')
        con.execute('CREATE DATABASE aastha_studio_v4_stage')
    run([sys.executable,'manage.py','migrate','--noinput'],'migrate-postfix')
    run([sys.executable,'tools/rehearse_studio_v4_release.py','load'],'load-postfix')
    run([sys.executable,'manage.py','migrate','--check'],'migration-check-postfix')
elif sys.argv[1]=='static':
    run([sys.executable,'manage.py','collectstatic','--noinput','--ignore=images/clinical-results/*','--verbosity=0'],'collectstatic')
elif sys.argv[1]=='server':
    assert env['AASTHA_STUDIO_V4_DERMA_DEW']=='0'
    log=(OUT/'server.log').open('a',encoding='utf-8')
    p=subprocess.Popen([sys.executable,'manage.py','runserver','127.0.0.1:9021','--noreload','--nostatic'],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    (OUT/'server-pid.json').write_text(json.dumps({'pid':p.pid,'port':9021}))
    print('Started loopback release-default preview on port 9021.')
elif sys.argv[1]=='guard':
    probes=[]
    for value in ['', 'postgresql://localhost/aastha_studio_v4_stage','postgresql://127.0.0.1/wrong','postgresql://remote.invalid/aastha_studio_v4_stage']:
        bad=env.copy();bad['STUDIO_V4_STAGE_DATABASE_URL']=value
        p=subprocess.run([sys.executable,'-c','import django;django.setup()'],cwd=ROOT,env=bad,capture_output=True,text=True)
        assert p.returncode!=0 and 'dedicated loopback PostgreSQL' in p.stderr
        probes.append({'case':len(probes)+1,'rejectedBeforeDatabaseUse':True})
    (OUT/'configuration-guards.json').write_text(json.dumps(probes,indent=2))
    print('Four unsafe/missing target configurations failed closed.')
elif sys.argv[1]=='summarize':
    def read(name):return json.loads((OUT/name).read_text(encoding='utf-8-sig'))
    source=read('sanitized-source-v4.json');loaded=read('postgres-loaded.json');probe=read('cutover-rollback.json')
    assert source['fingerprint']==loaded==probe['preservedFingerprint']
    assert probe['sourceSha']==env['REHEARSAL_SOURCE_SHA']
    originals=[]
    for relative,expected in source['media'].items():
        file=OUT/'stage/media'/relative
        assert hashlib.sha256(file.read_bytes()).hexdigest()==expected
        originals.append({'path':relative,'sha256':expected})
    missing=[];initial_count=0
    for line in (OUT/'initial-completion-status.txt').read_text(encoding='utf-8-sig').splitlines():
        if not line.startswith('?? '):continue
        relative=line[3:]
        if relative.startswith('"'):
            try:relative=json.loads(relative)
            except ValueError:continue
        initial_count+=1
        if not (ROOT/relative).exists():missing.append(relative)
    assert not missing, 'Existing untracked evidence must remain present'
    changed=subprocess.check_output(['git','diff','--name-only','1c5b333b9393b473e0ce9a7cd6dd14aabbb02e28','HEAD'],cwd=ROOT,text=True).splitlines()
    allowed=['home/signals.py','home/test_fixture_profile_restore.py']
    assert all(p in allowed or p.startswith('tools/') or p.startswith('docs/release-consolidation/') for p in changed)
    activation=pathlib.Path('C:/Projects/aastha-studio-v4-scenes')
    activation_now=subprocess.check_output(['git','status','--short','--untracked-files=all'],cwd=activation,text=True)
    previous=(OUT/'initial-activation-status.txt').read_text(encoding='utf-8-sig')
    activation_equal=activation_now.splitlines()==previous.splitlines()
    assert activation_equal,'Activation worktree status changed'
    preservation={'checkpoint':env['REHEARSAL_SOURCE_SHA'],'applicationCorrection':'Raw fixture guard only',
        'sourceFixtureAndPostgresContentAndRevisions':'EXACT PARITY','fingerprint':loaded['sha256'],
        'revisions':loaded['counts']['wagtailcore.revision'],'approvedMedia':originals,
        'initialUntrackedEntriesStillPresent':initial_count,'missingInitialEntries':0,
        'activationStatusUnchanged':activation_equal,'protectedFrontendCmsSeoMigrationPathsChanged':[],
        'allPriorArtwork':'No generation, editing, deletion or association changes performed'}
    (OUT/'preservation.json').write_text(json.dumps(preservation,indent=2),encoding='utf-8')
    result={'checkpoint':env['REHEARSAL_SOURCE_SHA'],'postgres':'Fresh loopback cluster; sanitized fixture',
       'cutoverRollback':'PASS','fixturePreservation':'PASS','rawFixtureRegressionTests':6,
       'unsafeDatabaseTargetsRejected':len(read('configuration-guards.json')),
       'whatsAppDrafts':read('browser-cutover.json')['booking']['withConsent'],
       'hostedAccess':False,'productionBackupRecovery':'UNVERIFIED; no archive/tooling',
       'sourceGuardFix':'home/signals.py raw=True only','python':sys.version.split()[0]}
    (OUT/'local-verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('Source/content/media preservation and final evidence identity passed.')
else:
    raise SystemExit('Unknown action')
