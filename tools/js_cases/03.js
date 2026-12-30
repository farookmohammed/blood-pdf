print(/(?<y>\d{4})-(?<m>\d\d)/.exec("on 2014-05").groups.y, "aBc".replace(/b/i,x=>x+x), /^\p{Lu}/u.test("É"));
print("aaa".lastIndexOf("a"), "abc".padStart(5,"*"), " x ".trim()+"|", "abc".substr(-2,1), "x".repeat(3), "a-b-c".replaceAll("-","+"));
print([..."a1b2".matchAll(/[a-z](\d)/g)].map(m=>m[1]+"@"+m.index), /(?<=\$)\d+/.exec("cost $42")[0], /(a)|b/.exec("b"));
print(/a.c/s.test("a\nc"), /^b/m.test("a\nb"), /(\w+) \1/.test("hey hey"), "aaa".match(/a*?/)[0].length, "x".search(/y/));
var re=/a/y; re.lastIndex=1; print(re.test("ba"), re.lastIndex, /[^]/.test("\n"), String(new RegExp("/","g")), re.flags);
print(JSON.stringify({a:[1,"x",null,undefined,()=>1],b:undefined,c:new Date(0),d:"\u2028\n\ud800"},null,2));
print(JSON.stringify(JSON.parse('{"a":[1,2,{"b":null}],"c":"\\u0041"}',(k,v)=>typeof v=="number"?v+1:v)));
try{JSON.parse("{a")}catch(e){print(e.name)} try{var cy={};cy.c=cy;JSON.stringify(cy)}catch(e){print(e.name)}
print(new Date(2014,4,9,14,28,50).getTime(), new Date("2014-05-09T10:00:00Z").toISOString(), Date.UTC(2000,1,29), new Date(NaN).getTime());
print(new Date(0).toUTCString(), new Date("May 6, 2014 3:04 PM").getHours(), String(new Date(NaN)));
var u8=new Uint8Array([1,2,300]); print(u8, u8.length, new Float32Array([1.1])[0], new Uint8ClampedArray([300,-5])+"" );
var dv=new DataView(new ArrayBuffer(8)); dv.setFloat32(0,1.5); print(dv.getUint8(0), dv.getInt16(0,true)); print(new Int16Array(u8.buffer.slice(0,2))[0]);
print((25).toString(36), (1e21).toLocaleString===undefined, 0.000001, 1e-7, 123456789012345680000, (0.1).toPrecision(21), (1.005).toFixed(2), (12345.678).toExponential(2), 5e-324, 1.7976931348623157e308);
print(Number("0b101"), Number(""), Number(" 12 "), Number("1_0"), 1_000, 0o17, +[], +{}, [] + {}, [1]==1, null==0, null>=0, "b">"a", NaN!=NaN);
print(encodeURIComponent("é &"), decodeURIComponent("%C3%A9"), encodeURI("a b?c=1"), escape("é u"), unescape("%u0041%41"));
print(Object.getOwnPropertyNames(class{static m(){}}), Object.entries({a:1}).join(), Object.fromEntries([["q",1]]).q, Object.is(-0,0));
var fr=Object.freeze({a:1}); fr.a=2; print(fr.a, Object.isFrozen(fr)); (function(){"use strict"; try{fr.a=2}catch(e){print(e.message)} try{undefinedVar=1}catch(e){print(e.message)} try{delete fr.a}catch(e){print(e.message)}})();
try{ let q=1; q(); }catch(e){print(e.message)} try{ const q=1; q=2 }catch(e){print(e.message)} try{ tdz; let tdz=1 }catch(e){print(e.message)}
try{ new (()=>1) }catch(e){print(e.message)} try{ [].reduce((a,b)=>a) }catch(e){print(e.message)} try{ new Array(-1) }catch(e){print(e.name,e.message)}
try{ ({}).x.y }catch(e){print(e.message)} try{ var n=null; n[0]=1 }catch(e){print(e.message)} try{ let {a}=null }catch(e){print(e.name)} try{ let [a]={} }catch(e){print(e.name)}
try{ (function r(){r()})() }catch(e){print(e.name,e.message)}
try{ eval("var 1a") }catch(e){print(e.name,e.message)} try{ eval("foo bar") }catch(e){print(e.name,e.message)} try{ eval("(") }catch(e){print(e.name,e.message)}
try{ class Q{constructor(){}} Q() }catch(e){print(e.message)} try{ class D extends Object{constructor(){}} new D }catch(e){print(e.message)}
print([1,2,3,4,5].copyWithin(0,3)+"", [1,2,3].fill(0,1)+"", [1,2,3,4].splice(1,2)+"", [3,4].concat([5],6)+"", [1,2,3].includes(2), [,1].hasOwnProperty(0), [1,2,3].reverse()+"", [5,1].toSorted()+"", [1,2].with(0,9)+"");
print("ß".toUpperCase(), "İ".toLowerCase().length, "é".normalize("NFD").length, "a".localeCompare("b"), "abc".codePointAt(1), String.fromCodePoint(128512).length, "😀".at(0)=="\ud83d");
print(isNaN("x"), Number.isInteger(5.0), Number.MAX_SAFE_INTEGER, Math.sign(-3), Math.trunc(-4.7), Math.fround(5.5), Math.clz32(1), Math.imul(3,4), Math.cbrt(27), Math.log2(8), Math.atan2(1,1), Math.sinh(1), Math.expm1(1e-10));
var ws=new WeakMap, kk={}; ws.set(kk,1); print(ws.get(kk), ws.has({})); print(Object.prototype.toString.call([]), Object.prototype.toString.call(null), String(function foo(a){ return a }), (()=>1)+"");
print(Array.isArray([]), [1,2,3].indexOf(4), Array.of(7).length, [..."ab"].entries().next().value+"", Object.groupBy([1,2,3],x=>x%2?"o":"e").o+"");
