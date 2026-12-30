function* gen(){ var x=yield 1; print("got",x); try{ yield 2 } finally{ print("cleanup") } return 3 }
var g=gen(); print(JSON.stringify(g.next()), JSON.stringify(g.next("hi")), JSON.stringify(g.return(9)), JSON.stringify(g.next()));
function* d(){ var r=yield* gen(); print("r",r); yield* [7,8] } print([...d()]);
async function af(){ print("a1"); await null; print("a2"); try{ await Promise.reject(new Error("boo")) }catch(e){ print(e.message) } return 5 }
af().then(v=>print("then",v)); print("sync");
Promise.all([1,Promise.resolve(2)]).then(v=>print("all",v));
Promise.race([new Promise(()=>{}),Promise.resolve("r")]).then(v=>print("race",v)).finally(()=>print("fin"));
Promise.allSettled([Promise.reject(1),2]).then(v=>print(JSON.stringify(v)));
Promise.any([Promise.reject(1),Promise.reject(2)]).catch(e=>print(e.name,e.errors,e.message));
async function* ag(){ yield 1; yield Promise.resolve(2); return 3 }
(async()=>{ for await (var x of ag()) print("ag",x); for await (var y of [Promise.resolve(4),5]) print("y",y) })();
var it={[Symbol.iterator](){ var i=0; return {next(){return {done:i>=3,value:i++}}, return(){print("ret"); return {}}} }};
for(var x of it){ if(x==1)break; print(x) }
var [aa]=it; print(aa);
var m=new Map([[1,"a"],["k",2],[NaN,3]]); print(m.size,m.get(NaN),[...m.keys()]); m.delete(1); m.forEach((v,k)=>print(k,v));
var st=new Set([1,1,2]); print(st.size,[...st]);
var p=new Proxy({a:1},{get(t,k){return k in t?t[k]:"no "+String(k)}, has(){return true}, ownKeys(){return ["a","z"]}, getOwnPropertyDescriptor(t,k){return {value:1,enumerable:true,configurable:true}}});
print(p.a,p.b,"q" in p,Object.keys(p));
print(Reflect.ownKeys({b:1,2:1,1:1,[Symbol("s")]:1}).map(String));
class C{ #p=1; static s=3; f=this.#p+1; get p(){return this.#p} set p(v){this.#p=v} static #h(){return "h"} static t(){return C.#h()} has(o){return #p in o} static{ this.blk="blk" } }
var c=new C; c.p=10; print(c.p,c.f,C.s,C.t(),c.has(c),c.has({}),C.blk);
print(c?.zz?.y, null??"d", 0||"e", 2**10, 7%3, -7%3, 5>>>1, -5>>>28, -5>>1, 1<<31);
var o={a:{b:[1,2]}}; o.a.b[1]++; o.a.b[0]+=5; print(o.a.b); o.z??=4; o.z&&=6; print(o.z);
print(0n+123456789012345678901234567890n*2n, 7n/2n, (-7n)%3n, 2n**70n, BigInt.asIntN(8,255n));
function args(){ arguments[0]=9; return arguments.length+":"+[].slice.call(arguments) } print(args(1,2,3));
print((function(){ "use strict"; return this })(), (function(){return typeof this})());
function T(){ if(!new.target) return "no"; this.a=1 } print(T(), new T().a);
print(String(Symbol("x")), Symbol.for("a")===Symbol.for("a"), Symbol("d").description);
var tag=(s,...v)=>s.raw.join("|")+v.join(","); print(tag`a\n${1}b${2}c`);
eval("var ev=3"); print(ev); (function(){ var l=1; eval("l=2; var nn=4"); print(l,nn) })(); print((0,eval)("typeof nn"));
with({wx:5}){ print(wx) }
print(new Function("a","b","return a*b")(3,4));
print([1,[2,[3,[4]]]].flat(Infinity)+"", [1,2,3].at(-1), Array.from({length:3},(_, i)=>i*i)+"", [1,2,3,4].findLast(x=>x%2));
