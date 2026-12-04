'use strict';
function classify(paths,rules){
 const out=new Set();
 for(const p of paths){
  if(/^(?:[^/]+\.md|docs\/.+\.md|\.agents\/.+\.md)$/.test(p))continue;
  const matches=rules.filter(([pattern])=>new RegExp(pattern).test(p));
  if(!matches.length)return ["full"];
  for(const [,groups] of matches)for(const g of groups)out.add(g);
 }
 if(out.has("android"))out.delete("apk"); // Android includes the actual APK download job.
 return out.has("full")?["full"]:[...out].sort();
}
const fs=require('node:fs'),cp=require('node:child_process'),assert=require('node:assert/strict');
const cfg=JSON.parse(fs.readFileSync('.github/ci/policy.json','utf8'));
const git=(...a)=>cp.execFileSync('git',a,{encoding:'utf8',maxBuffer:32*1024*1024}).trim();
const api=p=>JSON.parse(cp.execFileSync('gh',['api',p],{encoding:'utf8',maxBuffer:16*1024*1024}));
function ancestor(a,b){try{git('merge-base','--is-ancestor',a,b);return true}catch{return false}}
// The current plan is the authority; an earlier run must prove every required job on the same tree.
function reusable(jobs,groups){
 const ok=n=>jobs.some(j=>j.name===n&&j.status==='completed'&&j.conclusion==='success');
 if(!ok('FAST CI')||jobs.some(j=>j.status!=='completed'||!['success','skipped'].includes(j.conclusion)))return false;
 const full=cfg.fullJobs.every(n=>ok('FULL fallback / '+n));
 return full||(!groups.includes('full')&&groups.length>0&&groups.every(g=>g==='android'?(ok('SMART android / android')&&ok('SMART android / apk')):ok('SMART '+g)));
}
// The Actions API head_sha may be the PR source rather than the checked-out merge tree.
function receiptMatches(receipt,run,tree,repo,groups){
 if(!receipt||receipt.schema!==1||receipt.repository!==repo||receipt.runId!==run.id||receipt.attempt!==run.run_attempt||receipt.tree!==tree)return false;
 return receipt.full===true||(!groups.includes('full')&&Array.isArray(receipt.groups)&&groups.every(g=>receipt.groups.includes(g)));
}
function readReceipt(repo,run){
 const name='ci-plan-'+run.run_attempt;
 const artifacts=api('repos/'+repo+'/actions/runs/'+run.id+'/artifacts?per_page=100').artifacts;
 const a=artifacts.find(a=>a.name===name&&!a.expired&&a.size_in_bytes>0&&a.size_in_bytes<1024*1024);
 if(!a)return null;
 const tmp=fs.mkdtempSync(require('node:path').join(require('node:os').tmpdir(),'banyu-ci-'));
 try{
  const zip=require('node:path').join(tmp,'receipt.zip');
  fs.writeFileSync(zip,cp.execFileSync('gh',['api','repos/'+repo+'/actions/artifacts/'+a.id+'/zip'],{maxBuffer:1024*1024}));
  return JSON.parse(cp.execFileSync('unzip',['-p',zip,'ci-plan.json'],{encoding:'utf8',maxBuffer:64*1024}));
 }finally{fs.rmSync(tmp,{recursive:true,force:true});}
}
// Audit active entrypoints against the executable SMART dispatcher and original FULL inventory.
function auditEntrypoints(){
 const script=fs.readFileSync('.github/ci/smart.sh','utf8'),full=fs.readFileSync('.github/workflows/ci.yml','utf8');
 assert.deepEqual(Object.keys(cfg.entrypoints).sort(),[...cfg.groups].sort());
 for(const group of cfg.groups){
  if(group==='android'){
   const scoped=fs.readFileSync('.github/workflows/android-shell.yml','utf8');
   const nativeAndApk=full.slice(full.indexOf('\n  android:\n'));
   assert(scoped.endsWith(nativeAndApk),'Scoped Android and FULL native/APK jobs must remain identical');
   assert(scoped.includes('bash android/tests/emulator.sh')&&scoped.includes('bash .github/ci/smart.sh apk'));
   assert.deepEqual(cfg.androidShellPaths.map(p=>classify([p],cfg.rules)),cfg.androidShellPaths.map(()=>['android']));
   for(const p of cfg.entrypoints.android)assert(fs.existsSync(p),'missing native gate entrypoint '+p);
   continue;
  }
  const part=script.split('  '+group+')\n')[1]?.split('\n    ;;')[0];
  assert(part,'missing SMART case '+group);
  for(const path of cfg.entrypoints[group]){
   assert(fs.existsSync(path),'missing entrypoint '+path);
   const name=path.split('/').pop(),stem=name.endsWith('.py')?name.slice(0,-3):name;
   assert(part.includes(path)||part.includes(name)||(group==='backend'&&part.includes(stem)),'entrypoint not invoked by '+group+': '+path);
  }
 }
 for(const job of cfg.fullJobs)assert(full.split('\n').includes('  '+job+':'),'missing original FULL job '+job);
 assert(full.includes('bash .github/ci/smart.sh audio'),'FULL must execute existing audio checks');
}
function selftest(){
 auditEntrypoints();
 assert.deepEqual(classify(['README.md','docs/DEPLOYMENT.md','.agents/skills/game-development-workflow/SKILL.md'],cfg.rules),[]);
 assert.deepEqual(classify(['unknown/new-core.ts'],cfg.rules),['full']);
 assert.deepEqual(classify(['.github/workflows/ci.yml'],cfg.rules),['full']);
 for(const [p,expected] of cfg.examples)assert.deepEqual(classify([p],cfg.rules),expected,p);
 const union=[...new Set(cfg.examples.slice(0,2).flatMap(([,x])=>x))].sort();
 assert.deepEqual(classify(cfg.examples.slice(0,2).map(([p])=>p),cfg.rules),union.includes('full')?['full']:union);
 for(const [,groups] of cfg.rules)for(const g of groups)assert(g==='full'||cfg.groups.includes(g),g);
 const ok=name=>({name,status:'completed',conclusion:'success'});
 assert.deepEqual(classify(['static/apk-download.js','README.md'],cfg.rules),['apk']);
 assert.deepEqual(classify(['static/apk-download.js','static/diorama.js'],cfg.rules),['full']);
 assert.deepEqual(classify(['static/apk-download.js','coastfarm.py'],cfg.rules),['apk','backend','journey']);
 assert(reusable([ok('FAST CI'),ok('SMART apk')],['apk']));
 assert(!reusable([ok('FAST CI'),ok('SMART apk')],['apk','mobile']));
 assert(!reusable([ok('FAST CI'),ok('SMART apk')],['full']));
 assert(!reusable([ok('FAST CI'),ok('SMART apk'),{...ok('SMART mobile'),conclusion:'failure'}],['apk']));
 assert(!reusable([ok('FAST CI'),{...ok('SMART apk'),conclusion:'skipped'}],['apk']));
 assert(reusable([ok('FAST CI'),...cfg.fullJobs.map(n=>ok('FULL fallback / '+n))],['full']));
 assert(!reusable([ok('FAST CI'),...cfg.fullJobs.slice(1).map(n=>ok('FULL fallback / '+n))],['full']));
 const run={id:42,run_attempt:1},receipt={schema:1,repository:'repo',runId:42,attempt:1,tree:'tree',full:false,groups:['apk']};
 assert(receiptMatches(receipt,run,'tree','repo',['apk']));
 assert(!receiptMatches(receipt,run,'other','repo',['apk']));
 assert(!receiptMatches(receipt,{...run,run_attempt:2},'tree','repo',['apk']));
 assert(!receiptMatches(receipt,run,'tree','repo',['full']));
 assert(!receiptMatches(receipt,run,'tree','repo',['apk','mobile']));
 assert(receiptMatches({...receipt,full:true},run,'tree','repo',['full']));
 assert.deepEqual(classify(['tests/audio_rc7.test.mjs','README.md'],cfg.rules),['audio']);
 assert.deepEqual(classify(['tests/audio_rc7.test.mjs','static/diorama.js'],cfg.rules),['full']);
 assert.deepEqual(classify(['tests/audio_rc7.test.mjs','static/apk-download.js'],cfg.rules),['apk','audio']);
 assert.deepEqual(classify(['tests/player_live_r15.py','tests/mobile_live_r08.py'],cfg.rules),['journey','mobile','visual']);
 assert.deepEqual(classify(['Dockerfile','tests/test_deploy_rc9.py'],cfg.rules),['apk','docker']);
 assert(!reusable([ok('FAST CI'),ok('SMART apk'),{...ok('SMART audio'),conclusion:'cancelled'}],['apk','audio']));
 assert.deepEqual(classify([cfg.androidShellPaths[0],'static/apk-download.js'],cfg.rules),['android']);
 assert.deepEqual(classify([cfg.androidShellPaths[0],'main.py'],cfg.rules),['full']);
 assert.deepEqual(classify([cfg.androidShellPaths[0],'android/app/build.gradle'],cfg.rules),['full']);
 assert(reusable([ok('FAST CI'),ok('SMART android / android'),ok('SMART android / apk')],['android']));
 assert(!reusable([ok('FAST CI'),ok('SMART android / android')],['android']));
 assert(!reusable([ok('FAST CI'),ok('SMART android / apk')],['android']));
 cp.execFileSync('node',['.github/ci/android-release-scope.cjs','--self-test'],{stdio:'inherit'});
 console.log('PASS entrypoint inventory, routing, mixed dependencies, cumulative scope, unknown fallback and exact-tree evidence coverage');
}
function checkFiles(paths){
 for(const p of paths){if(!fs.existsSync(p)||!fs.statSync(p).isFile())continue;
  if(/\.(?:mjs|cjs|js)$/.test(p))cp.execFileSync('node',['--check',p],{stdio:'inherit'});
  else if(/\.py$/.test(p))cp.execFileSync('python3',['-c','import sys; from pathlib import Path; p=Path(sys.argv[1]); compile(p.read_bytes(),str(p),"exec")',p],{stdio:'inherit'});
  else if(/\.sh$/.test(p))cp.execFileSync('bash',['-n',p],{stdio:'inherit'});
  else if(/\.json$/.test(p))JSON.parse(fs.readFileSync(p,'utf8'));
 }
}
function plan(){
 const head=git('rev-parse','HEAD'),event=JSON.parse(fs.readFileSync(process.env.GITHUB_EVENT_PATH,'utf8')),repo=process.env.GITHUB_REPOSITORY;
 let base=null,why='';
 const isPR=process.env.GITHUB_EVENT_NAME==='pull_request';
 // PRs must include unresolved cumulative main changes as well, not just their own diff.
 const target=isPR?event.pull_request.base.sha:head;
 try{
  if(!ancestor(target,head))throw Error('target is not an ancestor of tested checkout');
  const runs=api('repos/'+repo+'/actions/workflows/smart-ci.yml/runs?branch=main&event=push&status=success&per_page=100').workflow_runs;
  base=runs.find(r=>r.id!==Number(process.env.GITHUB_RUN_ID)&&r.head_sha!==head&&ancestor(r.head_sha,target))?.head_sha||null;
 }catch(e){console.warn('No proven previous baseline:',e.message)}
 why=base?(isPR?'PR plus cumulative main changes':'cumulative main changes since successful SMART CI'):'no proven baseline; fail closed to FULL';
 let paths=[],groups=['full'];
 if(base){
  paths=cp.execFileSync('git',['diff','--name-only','--no-renames','-z',base,head],{encoding:'utf8',maxBuffer:32*1024*1024}).split('\0').filter(Boolean);
  groups=classify(paths,cfg.rules);checkFiles(paths);
 }
 // Reuse complete successful PR evidence only on an identical tree; never a release receipt.
 if(groups.length&&process.env.GITHUB_EVENT_NAME==='push'){
  try{const tree=git('rev-parse','HEAD^{tree}'),runs=api('repos/'+repo+'/actions/workflows/smart-ci.yml/runs?event=pull_request&status=success&per_page=30').workflow_runs;
   for(const r of runs){
    let receipt;try{receipt=readReceipt(repo,r)}catch(e){console.warn('Unreadable plan receipt',r.id,e.message);continue;}
    if(!receiptMatches(receipt,r,tree,repo,groups))continue;
    const jobs=api('repos/'+repo+'/actions/runs/'+r.id+'/jobs?per_page=100').jobs;
    if(reusable(jobs,groups)){groups=[];why+='; reused identical PR tree with all selected checks '+r.id;break;}
   }
  }catch(e){console.warn('No reusable evidence; running planned checks:',e.message)}
 }
 const full=groups.includes('full'),selected=full?[]:groups;
 const tree=git('rev-parse','HEAD^{tree}');
 const receipt={schema:1,repository:repo,runId:Number(process.env.GITHUB_RUN_ID),attempt:Number(process.env.GITHUB_RUN_ATTEMPT),head,tree,base,why,paths,full,groups:selected};
 fs.writeFileSync('ci-plan.json',JSON.stringify(receipt,null,2));
 console.log(JSON.stringify(receipt,null,2));
 fs.appendFileSync(process.env.GITHUB_OUTPUT,'full='+full+'\ngroups='+JSON.stringify(selected.filter(g=>g!=='android'))+'\nandroid='+selected.includes('android')+'\n');
 if(process.env.GITHUB_STEP_SUMMARY)fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY,'## CI plan\n- Base: '+(base||'unproven')+'\n- Head: '+head+'\n- '+why+'\n- '+(full?'FULL fallback':selected.length?'SMART: '+selected.join(', '):'No game tests selected')+'\n');
}
selftest();if(process.argv.includes('--plan'))plan();
