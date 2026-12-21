// A key only describes a public reference. There are no personal fields in the model.
export const keyOf = (form, box) => form.id + '-' + box.box.toLowerCase();
export const rowsOf = data => data.forms.flatMap(form =>
  form.boxes.map(box => ({form, box, key:keyOf(form, box)})));
const compact = value => value.toLowerCase().replace(/[()\s]/g,'');
const boxNumber = value => value.replace(/^0+/, '').toUpperCase();
export function search(data, text) {
  const query = text.trim().toLowerCase().replaceAll(/[()]/g,'').replaceAll(/\s+/g, ' ');
  if (!query) return {type:'blank', rows:[]};
  if (/\d{6,}/.test(query) || (query.match(/\d/g)||[]).length>=9)
    return {type:'invalid',rows:[]};
  const all=rowsOf(data);
  const line = query.match(/^(?:line\s*)?(\d{5})$/);
  if (line) return {type:'line', line:line[1], rows:all.filter(x=>x.box.lines.includes(line[1]))};
  const number = query.match(/^(?:box\s*)?(\d{1,3}[a-z]?)$/);
  if (number) return {type:'box', rows:all.filter(x=>boxNumber(x.box.box)===boxNumber(number[1]))};
  const bySlip = query.match(/^(t\d[a-z]*)[ .-]*(?:box\s*)?(\d{1,3}[a-z]?)?$/);
  if (bySlip) return {type:'slip',rows:all.filter(x=>compact(x.form.name)===bySlip[1] &&
      (!bySlip[2]||boxNumber(bySlip[2])===boxNumber(x.box.box)))};
  const parts=query.split(' ').filter(t=>t!=='box');
  if(!parts.length)return {type:'blank',rows:[]};
  return {type:'topic',rows:all.filter(({form,box})=>{
    const body=[form.id,form.title,box.title,...box.lines.map(k=>data.lines[k].label)].join(' ').toLowerCase();
    return parts.every(term=>/^t\d/.test(term)?term===form.id:/^\d/.test(term)?
      boxNumber(term)===boxNumber(box.box):body.includes(term));
  })};
}
export function reference(data, hash) {
  const value=hash.toLowerCase().replace(/^#/,'');
  if (/^line-\d{5}$/.test(value) && data.lines[value.slice(5)]) return {line:value.slice(5)};
  if (/^box-\d{1,3}[a-z]?$/.test(value))return {boxNumber:value.slice(4)};
  return rowsOf(data).find(x=>x.key===value);
}
export function noteFor(item) {
  if(item.box.lines.length)return item.box.lines.join(' / ');
  if(item.box.kind==='Schedule')return 'Schedule only';
  if(item.box.kind==='Included')return 'Already included';
  return 'Reference only';
}
export function flip(list,key) {
  return list.includes(key)?list.filter(k=>k!==key):[...list,key];
}
