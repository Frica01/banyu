'use strict';
// Owner-authorized, one-time BANYU V4 APK exception, not a production or general FULL gate.
const cp=require('node:child_process'),fs=require('node:fs'),assert=require('node:assert/strict');
const REPO='Frica01/banyu',BASE='8a357469c6035905568cdc3803aabc3a01d02665',ANCHOR='dda4bb8efc0377480cba73a78afa88b080d6f6db';
const BASE_RUN=47276403048,BASE_WORKFLOW=437829964,BASE_ATTEMPT=2;
const FULL=['test','visual','mobile','journey','immersive','android','apk'],SCOPED=['scope','android','apk'];
const AUDITED=[".agents/skills/game-development-workflow/SKILL.md",".github/ci/plan.cjs",".github/ci/policy.json",".github/ci/selection.cjs",".github/ci/smart.sh",".github/workflows/android-stable.yml",".github/workflows/ci.yml",".github/workflows/smart-ci.yml","AGENTS.md","CONTEXT.md","DEVELOPMENT.md","TEST-REPORT.md","android/README.md","android/app/src/androidTest/java/com/frica/banyu/AndroidShellTest.java","android/app/src/androidTest/java/com/frica/banyu/ApkUpdaterTest.java","android/app/src/main/java/com/frica/banyu/ApkUpdater.java","android/app/src/main/java/com/frica/banyu/GameEntry.java","android/app/src/main/res/xml/network_security_config.xml","android/tests/check_entry.py","android/tests/prefix_app.py","docs/CI-REVOLUTION-III.md","downloads/BANYU-SHA256.txt","downloads/BANYU.apk","downloads/android-update.json"];
const CHANGED=[".github/ci/apk-v4-gate.cjs",".github/workflows/android-stable.yml",".github/workflows/apk-v4-scope.yml","AGENTS.md","CONTEXT.md","DEVELOPMENT.md","TEST-REPORT.md","android/README.md"];
const same=(a,b)=>Array.isArray(a)&&a.length===b.length&&JSON.stringify([...a].sort())===JSON.stringify([...b].sort());
const validVersion=v=>['','auto','4'].includes(String(v??'').trim());
function runOK(r,sha,workflow,path,events){
 return !!(r&&r.head_sha===sha&&r.workflow_id===workflow&&r.path===path&&r.head_branch==='main'&&r.head_repository?.full_name===REPO&&r.status==='completed'&&r.conclusion==='success'&&events.includes(r.event)&&Number.isInteger(r.run_attempt)&&r.run_attempt>=1);
}
function jobsOK(p,r,names){
 return !!(p&&Array.isArray(p.jobs)&&p.total_count===p.jobs.length&&same(p.jobs.map(j=>j.name),names)&&p.jobs.every(j=>j.run_id===r.id&&j.head_sha===r.head_sha&&j.status==='completed'&&j.conclusion==='success'&&Number.isInteger(j.run_attempt)&&j.run_attempt>=1&&j.run_attempt<=r.run_attempt));
}
function selftest(){
 const r={id:1,head_sha:'sha',workflow_id:2,path:'.github/workflows/apk-v4-scope.yml',head_branch:'main',head_repository:{full_name:REPO},status:'completed',conclusion:'success',event:'push',run_attempt:2};
 const jobs=SCOPED.map(name=>({name,run_id:1,head_sha:'sha',status:'completed',conclusion:'success',run_attempt:2})),p={total_count:3,jobs};
 const check=x=>runOK(x,'sha',2,r.path,['push','workflow_dispatch']);
 assert(check(r));for(const bad of [{head_sha:'old'},{workflow_id:3},{path:'other'},{head_branch:'pr'},{head_repository:{full_name:'other/repo'}},{conclusion:'failure'},{status:'in_progress'},{event:'pull_request'}])assert(!check({...r,...bad}));
 assert(jobsOK(p,r,SCOPED));assert(!jobsOK({...p,total_count:4},r,SCOPED));assert(!jobsOK({...p,jobs:jobs.slice(1)},r,SCOPED));
 for(const bad of [{conclusion:'failure'},{head_sha:'old'},{run_attempt:3},{run_id:99}])assert(!jobsOK({...p,jobs:[{...jobs[0],...bad},...jobs.slice(1)]},r,SCOPED));
 assert(same(CHANGED,[...CHANGED].reverse()));assert(!same([...CHANGED,'static/engine.js'],CHANGED));assert(!same(CHANGED.slice(1),CHANGED));assert(!same([...AUDITED,'main.py'],AUDITED));
 for(const v of ['auto','','4'])assert(validVersion(v));for(const v of ['3','5','04','-4','4.0'])assert(!validVersion(v));
 console.log('PASS 28 APK V4 scope, run identity, jobs and version assertions');
}
module.exports={selftest};
function main(){
 selftest();
 if(process.argv.includes('--self-test'))return;
 const verify=process.argv.includes('--verify'),scope=process.argv.includes('--scope');
 if(verify===scope)throw Error('choose --scope or --verify');
 const exec=(cmd,args)=>cp.execFileSync(cmd,args,{encoding:'utf8',maxBuffer:32*1024*1024}).trim();
 const git=(...args)=>exec('git',args),api=p=>JSON.parse(exec('gh',['api','repos/'+REPO+'/'+p]));
 const diff=(a,b)=>cp.execFileSync('git',['diff','--name-only','--no-renames','-z',a,b],{encoding:'utf8',maxBuffer:32*1024*1024}).split('\0').filter(Boolean);
 const head=git('rev-parse','HEAD');
 if(process.env.GITHUB_REPOSITORY!==REPO||process.env.GITHUB_REF!=='refs/heads/main'||process.env.GITHUB_SHA!==head||git('status','--porcelain','--untracked-files=all'))throw Error('exact clean main checkout required');
 if(git('ls-remote','origin','refs/heads/main').split(/\s+/)[0]!==head)throw Error('main moved');
 if(git('rev-list','--parents','-n','1',head)!==head+' '+ANCHOR)throw Error('V4 exception only for single audited child of '+ANCHOR);
 git('merge-base','--is-ancestor',BASE,ANCHOR);
 if(!same(diff(BASE,ANCHOR),AUDITED)||!same(diff(ANCHOR,head),CHANGED))throw Error('cumulative scope differs; independent FULL required');
 const m=JSON.parse(fs.readFileSync('downloads/android-update.json','utf8'));
 if(m.packageName!=='com.frica.banyu.android'||m.versionCode!==3||m.signerSha256!=='83621d808df986c94d846dd80dc14ffd47d8defdfd04bccf30e54b72cfeaba23'||m.sha256!=='0b9aec43dc6116ebaad51c0b592086b7c957fa4d8ade4261ed5eb5369b61fa25')throw Error('V3 baseline changed; exception expired');
 const old=api('actions/runs/'+BASE_RUN);
 if(old.id!==BASE_RUN||old.run_attempt!==BASE_ATTEMPT||!runOK(old,BASE,BASE_WORKFLOW,'.github/workflows/ci.yml',['workflow_dispatch'])||!jobsOK(api('actions/runs/'+old.id+'/jobs?filter=latest&per_page=100'),old,FULL))throw Error('historical FULL baseline incomplete');
 const again=api('actions/runs/'+old.id);
 if(again.run_attempt!==old.run_attempt||again.conclusion!=='success')throw Error('historical baseline changed while checking');
 console.log('Audited V4-only scope; historical FULL '+BASE_RUN+' attempt '+BASE_ATTEMPT+'; no whole-game release approval.');
 if(!verify)return;
 if(!validVersion(process.env.VERSION_REQUEST))throw Error('scoped exception can only sign V4');
 const path='.github/workflows/apk-v4-scope.yml',wf=api('actions/workflows/apk-v4-scope.yml');
 if(wf.path!==path||wf.state!=='active')throw Error('trusted scoped workflow unavailable');
 const list=api('actions/workflows/'+wf.id+'/runs?head_sha='+head+'&per_page=100');
 if(!Array.isArray(list.workflow_runs)||list.total_count!==list.workflow_runs.length)throw Error('incomplete scoped run history');
 const latest=list.workflow_runs.sort((a,b)=>b.id-a.id)[0];
 if(!runOK(latest,head,wf.id,path,['push','workflow_dispatch'])||!jobsOK(api('actions/runs/'+latest.id+'/jobs?filter=latest&per_page=100'),latest,SCOPED))throw Error('latest exact V4 scoped CI incomplete or failed');
 const fresh=api('actions/runs/'+latest.id);
 if(fresh.run_attempt!==latest.run_attempt||!runOK(fresh,head,wf.id,path,['push','workflow_dispatch']))throw Error('scoped run changed while checking');
 if(git('ls-remote','origin','refs/heads/main').split(/\s+/)[0]!==head)throw Error('main moved during gate');
 console.log('Accepted one-time APK V4 scoped evidence: '+latest.html_url+' attempt '+latest.run_attempt+' @ '+head+'; not a FULL or deployment receipt.');
}
if(require.main===module){try{main()}catch(e){console.error('APK V4 SCOPED RELEASE BLOCKED:',e.message);process.exitCode=1;}}
