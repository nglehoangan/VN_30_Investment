import { it, expect } from 'vitest';
import { readFileSync, readdirSync } from 'node:fs';
import path from 'node:path';
import ts from 'typescript';
import { snapshotHash, manifestDigest } from '../../src/infrastructure/fundamentals/snapshot-hash';

const adapter='src/infrastructure/market-boundary/cafef-standing-v2.ts';
const dir='docs/fundamental-data-engine/acb-final-admission-infrastructure/2026-11-30';
const json=name=>JSON.parse(readFileSync(path.join(dir,name),'utf8'));

function verifyRegisteredAdapter(){
  const {payload,ownerStatement}=json('CAFEF_ADDITIVE_V2_AUTHORITY_PROPOSAL.json');
  const decision=json('CAFEF_V2_REGISTERED_OWNER_DECISION.json');
  expect(decision.status).toBe('APPROVED');
  expect(decision.scope).toBe('CAFEF_RAW_CLOSE_VALUATION_ADDITIVE_SCHEMA_V2');
  expect(snapshotHash(payload)).toBe(decision.payloadHash);
  const statements=readFileSync(decision.ownerSource.path,'utf8');
  expect(manifestDigest(statements)).toBe(decision.ownerSource.sha256);
  expect(ownerStatement).toBe(`Approve exact CaféF additive schema version ${decision.payloadHash} for ${decision.scope}`);
  expect(statements.split(/\r?\n/)).toContain(ownerStatement);
  const pin=payload.code.find(entry=>entry.path===adapter);
  expect(manifestDigest(readFileSync(adapter,'utf8'))).toBe(pin.sha256);
}

it('only the owner-policy normalizer selects CafeF prices and the registered adapter checks native types',()=>{
  verifyRegisteredAdapter();
  const guards=[];
  const violations=[];
  function scan(directory){
    for(const entry of readdirSync(directory,{withFileTypes:true})){
      const file=path.join(directory,entry.name);
      if(file==='src/infrastructure/db/generated')continue;
      if(entry.isDirectory()){scan(file);continue;}
      if(!/\.[cm]?[jt]sx?$/.test(file))continue;
      const source=ts.createSourceFile(file,readFileSync(file,'utf8'),ts.ScriptTarget.Latest,true);
      function visit(node){
        let field;
        if(ts.isPropertyAccessExpression(node))field=node.name.text;
        if(ts.isElementAccessExpression(node)&&node.argumentExpression&&ts.isStringLiteralLike(node.argumentExpression))field=node.argumentExpression.text;
        if(field==='GiaDieuChinh'||(field==='GiaDongCua'&&file!=='src/domain/market-boundary/cafef-raw-close.ts')){
          // The registered transport guard never supplies a price to a calculation.
          const parent=node.parent;
          if(file===adapter && node.getText(source)==='nativeRow.GiaDongCua' &&
            (ts.isTypeOfExpression(parent) || (ts.isCallExpression(parent) &&
             parent.getText(source)==='Number.isFinite(nativeRow.GiaDongCua)'))){
            guards.push(parent.getText(source));
          } else violations.push(`${file}:${source.getLineAndCharacterOfPosition(node.getStart(source)).line+1}:${field}`);
        }
        ts.forEachChild(node,visit);
      }
      visit(source);
    }
  }
  scan('src');scan('app');
  expect(guards).toEqual(['typeof nativeRow.GiaDongCua','Number.isFinite(nativeRow.GiaDongCua)']);
  expect(violations).toEqual([]);
});
