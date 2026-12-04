'use strict';
// A FULL requirement is a release/acceptance gate, not an instruction to auto-launch heavy jobs.
function classify(paths,rules){
 const out=new Set();
 for(const p of paths){
  if(/^(?:[^/]+\.md|docs\/.+\.md|\.agents\/.+\.md|android\/README\.md)$/.test(p))continue;
  const matches=rules.filter(([pattern])=>new RegExp(pattern).test(p));
  if(!matches.length)return ['full'];
  for(const [,groups] of matches)for(const g of groups)out.add(g);
 }
 return out.has('full')?['full']:[...out].sort();
}
function select(paths,rules,required){
 const full=required.includes('full');
 // On a FULL-required change, run only the cheap, explicitly applicable Android diagnostic.
 // It does NOT satisfy the outstanding FULL gate or invalidate prior failed jobs.
 const diagnostics=full&&paths.some(p=>rules.some(([pattern,groups])=>groups.includes('android-config')&&new RegExp(pattern).test(p)))?['android-config']:[];
 return {full,groups:full?diagnostics:required};
}
module.exports={classify,select};
