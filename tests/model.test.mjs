import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {search,rowsOf,keyOf,reference,noteFor,flip} from '../web/model.mjs';
const data=JSON.parse(readFileSync(new URL('../web/guide.json',import.meta.url),'utf8'));
const keys=text=>search(data,text).rows.map(x=>x.key);

test('all public references can be reached from the slip and from each listed line',()=>{
  const all=rowsOf(data);
  assert.equal(all.length,data.forms.reduce((n,form)=>n+form.boxes.length,0));
  assert.equal(new Set(all.map(x=>x.key)).size,104);
  for(const x of all){
    assert.equal(keyOf(x.form,x.box),x.key);
    assert.deepEqual(reference(data,'#'+x.key),x);
    assert.deepEqual(keys(x.form.name+' box '+x.box.box),[x.key]);
    for(const line of x.box.lines)assert.ok(keys('line '+line).includes(x.key));
  }
  for(const n of Object.keys(data.lines))assert.ok(keys(n).length);
});
test('reverse lookup distinguishes the FHSA taxable withdrawal from withholding',()=>{
  const found=keys('Line 43700');
  assert.ok(found.includes('t4-22'));
  assert.ok(found.includes('t4fhsa-30'));
  assert.ok(!found.includes('t4fhsa-22'));
  assert.ok(keys('12905').includes('t4fhsa-22'));
  assert.deepEqual(keys('11900'),['t4e-14','t4e-18']);
  assert.deepEqual(reference(data,'#line-43700'),{line:'43700'});
});
test('slip syntax, padded digits, prefixes and suffixes',()=>{
  assert.deepEqual(keys(' t4a 22 '),['t4a-022']);
  assert.deepEqual(keys('T4A(P) 16'),['t4ap-16']);
  assert.deepEqual(keys('T4 16'),['t4-16']);
  assert.deepEqual(keys('t4-16a'),['t4-16a']);
  assert.ok(keys('Box 22').length>=5);
  assert.equal(keys('T4').length,data.forms[0].boxes.length);
  assert.ok(keys('dividends').includes('t5-25'));
  assert.deepEqual(reference(data,'#box-22'),{boxNumber:'22'});
});
test('missing, unknown and unsafe-looking inputs cannot produce instructions',()=>{
  for(const text of ['','T4 999','blargh','<script>','123456','123 456 789','99999'])assert.deepEqual(keys(text),[]);
  assert.equal(search(data,'123-456-789').type,'invalid');
  assert.equal(reference(data,'#line-99999'),undefined);
  assert.equal(reference(data,'#<script>'),undefined);
});
test('a box already included is identified and checklist edits preserve order',()=>{
  assert.equal(noteFor(reference(data,'#t4-40')),'Already included');
  assert.equal(noteFor(reference(data,'#t4-22')),'43700');
  const list=flip(['t4-14'],'t4-40');
  assert.deepEqual(list,['t4-14','t4-40']);
  assert.deepEqual(flip(list,'t4-14'),['t4-40']);
});

test('a reviewed box added beyond the defaults appears in both directions',()=>{
  const expanded=structuredClone(data);
  const sample={...expanded.forms[0].boxes[0],box:'999',title:'Synthetic test only'};
  expanded.forms[0].boxes.push(sample);
  assert.equal(search(expanded,'T4 999').rows[0].box,sample);
  assert.ok(search(expanded,sample.lines[0]).rows.some(x=>x.box===sample));
});
