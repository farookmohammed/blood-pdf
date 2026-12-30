print("hello", 1+2, 0.1+0.2, 1e21, -0, 1/3);
var a=[1,2,3]; print(a, a.length, a.map(function(x){return x*2}).join("-"));
function fib(n){return n<2?n:fib(n-1)+fib(n-2)} print(fib(15));
var o={x:1,get y(){return this.x+1}, [`k${1}`]:3}; print(o.y,o.k1,JSON.stringify(o));
let s=0; for(let i=0;i<10;i++){ if(i==3)continue; if(i==8)break; s+=i } print(s);
class A{ constructor(x){this.x=x} foo(){return "A"+this.x} static z(){return 9} get q(){return 5} }
class B extends A{ constructor(){super(7); this.y=2} foo(){return "B"+super.foo()} }
print(new B().foo(), A.z(), new B().q, B.z(), new B() instanceof A);
try{ null.foo }catch(e){ print(e.message, e.name, e instanceof TypeError) }
try{ undefined.foo() }catch(e){ print(e.message) }
try{ var u={}; u.f() }catch(e){ print(e.message) }
try{ zz }catch(e){ print(e.message, e) }
var {x,...r}={x:1,b:2,c:3}; print(x,JSON.stringify(r));
var [p,,q=5,...w]=[1,2,undefined,4,5]; print(p,q,w);
print([..."héllo"].length, `a${1+1}b`);
for (var k in {a:1,b:2}) print(k); for (var v of [5,6]) print(v);
print(typeof null, typeof undefined, typeof function(){}, typeof 1n, typeof Symbol());
switch(3){case 1: print("one"); case 3: print("three"); case 4: print("four"); break; default: print("d")}
print(((a,b=2,...c)=>a+b+c.length)(1,undefined,3,4));
lab: for(var i=0;i<3;i++){for(var j=0;j<3;j++){if(j==1)continue lab; if(i==2)break lab; print(i,j)}}
function f(){ try{ return 1 } finally { print("fin") } } print(f());
function g(){ for(var i=0;i<3;i++){ try{ continue } finally { print("c"+i) } } return "done" } print(g());
print([3,1,2].sort()+"", [10,9,1].sort()+"", [10,9,1].sort((a,b)=>a-b)+"");
print("abc".replace(/b/g,"[$&]"), "2014-05-06".match(/(\d+)-(\d+)/)[2], "a,b,c".split(","));
print(parseInt("0x1f"), parseFloat("3.14abc"), (255).toString(16), (0.5).toString(2), (1234.5678).toFixed(2));
print(Math.max(1,2,3), Math.round(2.5), Math.hypot(3,4));
