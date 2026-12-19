import assert from 'node:assert/strict';
import fs from 'node:fs';

const source=fs.readFileSync(new URL('../app/aktywnosc.js',import.meta.url),'utf8');
const {default:mount}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
let now=0,tick,cleared=false;
const handlers=new Map(),outputs=[];
Object.defineProperty(globalThis,'performance',{value:{now:()=>now},configurable:true});
globalThis.document={visibilityState:'visible',addEventListener:(name,fn)=>handlers.set(name,fn),removeEventListener:(name)=>handlers.delete(name)};
globalThis.setInterval=(fn)=>{tick=fn;return 1};
globalThis.clearInterval=()=>{cleared=true};
const render=(active=true)=>mount({data:{aktywne:active,sekundy:300},setTriggerValue:(key,value)=>outputs.push({key,value})});
assert.equal(render(false),undefined);assert.equal(handlers.size,0);
let cleanup=render();now=299999;tick();assert.equal(outputs.length,0);
// Pisanie w polu, zanim użytkownik je zatwierdzi, również resetuje zegar.
handlers.get('input')({get target(){throw new Error('Nie wolno czytać zawartości pól')}});
now=300000;tick();assert.equal(outputs.length,0);
now=600000;tick();assert.equal(outputs.length,1);
now=900000;tick();assert.equal(outputs.length,1);
cleanup();assert.equal(handlers.size,0);assert.equal(cleared,true);
now=0;outputs.length=0;cleanup=render();document.visibilityState='hidden';now=900000;tick();assert.equal(outputs.length,0);
document.visibilityState='visible';handlers.get('visibilitychange')();tick();assert.equal(outputs.length,0);
now=1200001;tick();assert.equal(outputs.length,1);cleanup();
console.log('OK: próg 5 min, aktywność w polach, jeden sygnał, ukryta karta, powrót i sprzątanie zdarzeń.');
