'use strict';
// Narrow Android-only release gate; never authorizes a web/production release.
const cp=require('node:child_process'),fs=require('node:fs'),assert=require('node:assert/strict');
const cfg=JSON.parse(fs.readFileSync('.github/ci/policy.json','utf8'));
const FULL_ID=437829964, SMART_ID=439475411;
const repo=cfg.repository;
const git=(...a)=>cp.execFileSync('git',a,{encoding:'utf8',maxBuffer:32*1024*1024}).trim();
const api=p=>JSON.parse(cp.execFileSync('gh',['api',p],{encoding:'utf8',maxBuffer:32*1024*1024}));
function scopeAllowed(paths){
 return paths.every(p=>cfg.androidShellPaths.includes(p)||/^(?:[^/]+\.md|docs\/.+\.md|\.agents\/.+\.md)$/.test(p));
}
function runType(r){
 if(r.status!=='completed'||r.conclusion!=='success'||r.head_branch!=='main'||!r.head_sha||r.head_repository?.full_name!==repo)return null;
 if(r.workflow_id===FULL_ID&&r.event==='workflow_dispatch')return 'full';
 if(r.workflow_id===SMART_ID&&r.event==='push')return 'smart';
 return null;
}
function completeJobs(jobs,kind){
 const names=kind==='full'?cfg.fullJobs:['FAST CI',...cfg.fullJobs.map(n=>'FULL fallback / '+n)];
 return names.every(n=>jobs.some(j=>j.name===n&&j.status==='completed'&&j.conclusion==='success')) &&
  jobs.every(j=>j.status==='completed'&&(j.conclusion==='success'||(kind==='smart'&&j.conclusion==='skipped'&&j.name.startsWith('SMART '))));
}
function ancestor(a,b){try{git('merge-base','--is-ancestor',a,b);return true}catch{return false}}
function diff(a,b){return cp.execFileSync('git',['diff','--name-only','--no-renames','-z',a,b],{encoding:'utf8',maxBuffer:32*1024*1024}).split('\0').filter(Boolean)}
function selftest(){
 assert(scopeAllowed(cfg.androidShellPaths));assert(scopeAllowed(['DEVELOPMENT.md',cfg.androidShellPaths[0]]));
 for(const p of ['main.py','static/diorama.js','android/app/build.gradle','android/app/src/main/AndroidManifest.xml','android/app/src/main/java/com/frica/banyu/ApkUpdater.java','.github/workflows/android-stable.yml','downloads/BANYU.apk','android/tests/emulator.sh','unknown.txt'])assert(!scopeAllowed([cfg.androidShellPaths[0],p]),p);
 const r={workflow_id:FULL_ID,status:'completed',conclusion:'success',head_branch:'main',head_sha:'a',head_repository:{full_name:repo},event:'workflow_dispatch'};
 const j=cfg.fullJobs.map(name=>({name,status:'completed',conclusion:'success'}));
 assert.equal(runType(r),'full');assert.equal(runType({...r,event:'pull_request'}),null);assert.equal(runType({...r,conclusion:'cancelled'}),null);
 assert.equal(runType({...r,workflow_id:SMART_ID,event:'push'}),'smart');assert.equal(runType({...r,head_repository:{full_name:'other/repo'}}),null);
 assert(completeJobs(j,'full'));assert(!completeJobs(j.slice(1),'full'));assert(!completeJobs([{...j[0],conclusion:'failure'},...j.slice(1)],'full'));
 const smart=[{name:'FAST CI',status:'completed',conclusion:'success'},...j.map(x=>({...x,name:'FULL fallback / '+x.name}))];
 assert(completeJobs(smart,'smart'));assert(!completeJobs(smart.slice(1),'smart'));assert(!completeJobs([smart[0]],'smart'));
 console.log('PASS Android release scope, fixed workflow IDs, exact main history, complete job and negative cases');
}
selftest();
if(process.argv.includes('--self-test'))process.exit(0);
try{
 const sha=git('rev-parse','HEAD');
 if(process.env.GITHUB_REPOSITORY!==repo||process.env.GITHUB_REF!=='refs/heads/main'||sha!==process.env.GITHUB_SHA)throw Error('exact main checkout required');
 if(git('ls-remote','origin','refs/heads/main').split(/\s+/)[0]!==sha)throw Error('main moved');
 const runs=[];
 // Fixed workflow IDs; only actual main FULL runs or complete main fallback runs qualify as game baseline.
 for(const id of [FULL_ID,SMART_ID]){
  const page=api('repos/'+repo+'/actions/workflows/'+id+'/runs?branch=main&status=success&per_page=100');
  runs.push(...page.workflow_runs);
 }
 runs.sort((a,b)=>Date.parse(b.created_at)-Date.parse(a.created_at));
 for(const r of runs){
  const kind=runType(r);
  if(!kind||!ancestor(r.head_sha,sha))continue;
  const paths=diff(r.head_sha,sha);
  // A changed game/CI path is never accepted against an older baseline.
  if(!scopeAllowed(paths))continue;
  const page=api('repos/'+repo+'/actions/runs/'+r.id+'/attempts/'+r.run_attempt+'/jobs?per_page=100');
  if(page.total_count!==page.jobs.length||!completeJobs(page.jobs,kind))continue;
  console.log('Accepted verified game baseline '+r.html_url+' @ '+r.head_sha+'; exact candidate '+sha+'; cumulative paths '+JSON.stringify(paths));
  if(process.env.GITHUB_STEP_SUMMARY)fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY,'## Android-only gate\n- Baseline: '+r.html_url+' @ '+r.head_sha+'\n- Candidate: '+sha+'\n- Scoped paths: '+JSON.stringify(paths)+'\n');
  process.exit(0);
 }
 throw Error('No complete game baseline with Android-only cumulative scope; require exact-main FULL first.');
}catch(e){console.error('ANDROID RELEASE BLOCKED:',e.message);process.exit(1)}
