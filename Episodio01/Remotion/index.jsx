import React from 'react';
import {registerRoot,Composition,AbsoluteFill,Img,staticFile,useCurrentFrame,interpolate,Audio} from 'remotion';
import {frames as originalFrames,captions as words} from './tiempo.json';
const frames=originalFrames+15;
const ink='#301b29', white='#fff0c1',gold='#ffbf40',red='#fa5038',mint='#49efd2';
const time=i=>Math.round(words[i].startMs*.03);
const clamp=x=>Math.min(1,Math.max(0,x));
const ease=x=>clamp(x)**2*(3-2*clamp(x));
const source=(prefix,f)=>'planos/'+prefix+f;
const layer=(x,y,w,h)=>({position:'absolute',left:x,top:y,width:w,height:h});
const font='Impact, Arial Black, sans-serif';
const shadow='0 9px 0 '+ink;
const text={fontFamily:font,WebkitTextStroke:'14px '+ink,paintOrder:'stroke fill',textShadow:shadow,color:white,textAlign:'center',whiteSpace:'nowrap',lineHeight:1.08};
const panel={border:'8px solid '+ink,borderRadius:18,boxShadow:shadow,backgroundColor:ink,color:white,textAlign:'center',fontFamily:font};
const pic=(n,style={})=><Img src={staticFile(n+'.png')} style={{...layer(0,0,1080,1920),...style}}/>;
const title=(str,y,size,color=white,extra={})=><div style={{...text,...layer(0,y,1080,'auto'),fontSize:size,color,...extra}}>{str}</div>;
function Cap({f,como}){
 const cuts=[0,5,9,14,17,20,23,25,28,31,34,36,39,42,46,49,52,54,56,59,61,63,65,67,71,74,76,78,81,84,85,88,91,93,96,99,102,104,105,108,111,114,116,118];
 let i=cuts.findLastIndex(i=>i<118&&time(i)<=f);
 if(f>=frames-14 || f===0)return null;
 const arr=words.slice(cuts[i],cuts[i+1]);
 if(i===0 && como) arr[0]={...arr[0],text:" ¿Cómo"};
 const len=arr.map(w=>w.text).join('').length;
 const size=i===0?80:i===2?64:Math.min(91,1370/len);
 if(i===0){
  const row=(start,end)=><div style={{display:"flex",gap:21,justifyContent:"center"}}>{arr.slice(start,end).map((w,k)=>{
   const n=start+k, active=f>=time(n)&&f<time(n+1);
   return <span key={n} style={{color:active?gold:white,textTransform:"uppercase"}}>{w.text.trim()}</span>
  })}</div>;
  return <div style={{...text,...layer(0,1240,1024,195),fontSize:size,lineHeight:1.16}}>{row(0,2)}{row(2,5)}</div>
 }
 return <div style={{...text,...layer(0,f<time(9)?1300:1360,1080,154),fontSize:size,opacity:1-ease((f-964)/7),display:'flex',alignItems:'center',justifyContent:'center',gap:25,transform:'translateX(-23px)'}}>
 {arr.map((w,j)=>{let d=f-time(cuts[i]+j);let on=d>=0&&(j===arr.length-1||f<time(cuts[i]+j+1));return <span key={w.startMs} style={{color:on?gold:'#fff9e8',transform:'scale('+(on?1.015+.034*(1-ease(d/4)):1)+')',textTransform:'uppercase'}}>{w.text.trim()}</span>})}
 </div>
}
const Can=({x,y,rot=0})=><div style={{...layer(x,y,123,151),background:'#a63730',border:'8px solid '+ink,borderRadius:22,transform:'rotate('+rot+'deg)',boxShadow:'inset 0 13px #d9b873,inset 0 -13px #d9b873'}}>
 <div style={{...layer(0,32,'100%',71),background:gold,display:'grid',placeItems:'center'}}><div style={{width:62,height:38,borderRadius:'100% 30%',background:'#783526',transform:'rotate(-23deg)',border:'5px solid '+ink}}/></div></div>;
function Poster({z,hit}){
 return <div style={{...layer(186,490,690,807),background:'#f4c571',boxShadow:'0 18px 0 #4c2024,0 27px 36px #381c2f66',border:'11px solid '+ink,transform:'rotate(-5deg) scale('+z+')',fontFamily:font,textAlign:'center',color:ink}}>
 <div style={{position:'absolute',inset:17,border:'5px solid '+ink}}/>
 <div style={{fontSize:126,marginTop:20}}>SE BUSCA</div>
 <div style={{...layer(69,194,535,370),background:'#e39148',overflow:'hidden',border:'7px solid '+ink}}>{pic('Heroe',{...layer(-22,-102,570,1014)})}</div>
 <div style={{...layer(0,575,'100%',165),fontSize:158,lineHeight:1.12,color:hit?'#ac3223':ink,transform:hit?'scale(1.09)':'none'}}>$5,000</div>
 </div>
}
function Boom({age}){
 if(age<0||age>35)return null;
 const p=age/35;
 return <AbsoluteFill style={{opacity:clamp((1-p)*3),transform:'scale('+(.15+1.6*(1-(1-p)**4))+')'}}>
 <svg viewBox="0 0 1080 1920" style={{width:1080,height:1920}}>
 {[ink,red,gold,white].map((col,j)=><polygon key={j} points={Array.from({length:38},(_,i)=>{const a=i*Math.PI/19+.15*p;const r=(i%2?302:610+119*Math.cos(i*9))*(1-j*.179);return [540+r*Math.cos(a),932+r*Math.sin(a)]}).join(' ')} fill={col}/>)}
 {Array.from({length:22},(_,i)=><circle key={i} cx={540+Math.cos(i*3.81)*(290+p*480)} cy={932+Math.sin(i*3.81)*(300+p*510)} r={(i%4+1)*15} fill={i%2?gold:red} stroke={ink} strokeWidth={7}/>)}</svg></AbsoluteFill>
}
function Juego({como=true}){
 const f=useCurrentFrame(),d=i=>f-time(i),on=i=>d(i)>=0,prog=(i,j)=>clamp(d(i)/(time(j)-time(i))),pop=(i,n=10)=>.83+.205*ease(d(i)/(n*.64))-.035*ease((d(i)-n*.64)/(n*.36));
 const zoom=(name,z,x=0,y=0,fx='none')=>pic(name,{transform:'translate('+x+'px,'+y+'px) scale('+z+')',filter:fx});

 const pan=(i,j)=>ease(prog(i,j));
 const anim=(style={},frame=f)=>pic(source('v',frame),style);
 const camera=(scale,x=0,y=0,angle=0)=>({transform:'translate('+x+'px,'+y+'px) rotate('+angle+'deg) scale('+scale+')'});
 const drift=(range,speed)=>range*Math.sin(speed*f);
 const hook=()=> <>
 {pic(source('b',f),camera(1.018+f*.0004,drift(6,.17),-3))}
 {anim({...layer(56,435,1024,1820),...camera(1+.07*pan(0,9),-14*prog(0,9),-30*prog(0,9))})}
 {pic('Escena_01',{clipPath:'inset(0 0 78.6% 0)',transform:'scale('+(1+.013*Math.sin(f*.24))+')',transformOrigin:'50% 12%'})}
 <div style={{...panel,...layer(661,1554,249,115),whiteSpace:'nowrap',fontSize:71,color:red,borderLeft:'12px solid '+red,transform:'scale('+(1+.17*Math.sin(Math.PI*prog(6,8)))+')'}}><span style={{color:gold}}>▮ </span>1 / 0</div>
 {f<5&&<AbsoluteFill style={{opacity:1-ease(f/5)}}>{pic('Escena_01')}</AbsoluteFill>}</>;
 const motes=(amount)=> <AbsoluteFill style={{pointerEvents:'none',overflow:'hidden'}}>{Array.from({length:amount},(_,i)=>{
 const u=((f*(1+i%3)*2.7+i*103)%1260)-80;
 const v=650+(i*223)%1210+Math.sin(f*.078+i)*39;
 return <div key={i} style={{...layer(u,v,7+i%5*5,4+i%4),background:'#ffdb88',borderRadius:'80%',opacity:.25+.16*Math.sin(i+f*.1),transform:'rotate(-17deg)'}}/>})}</AbsoluteFill>;
 const kick=(frame,len=8)=>frame>=0?clamp(1-frame/len):0;
 const dust=(a,x,y)=>a<0||a>16?null:Array.from({length:7},(_,j)=><div key={j} style={{...layer(x+(j-3)*a*4,y-a*(2+3*(j%3)),23+a*3,13+a*2),borderRadius:'50%',background:'#ffd28d',opacity:.6*(1-a/16)}}/>);
 const age=d(85),jolt=d(84);
 const cash=<div style={{...panel,...layer(63,157,278,120),fontSize:76,borderColor:gold,color:gold,transform:'scale('+pop(23)+')'}}>● $2</div>;
 let scene;
 if(!on(9))scene=hook();
 else if(!on(34))scene=<>
 
 {on(20)&&!on(27)?anim(camera(1.028+pan(20,27)*.055)):anim(camera(1.05+prog(9,34)*.11),on(27)?130-(f-190):f)}
 {(!on(20)||on(27))&&<AbsoluteFill style={{transform:'translate('+drift(16,.071)+'px,'+((1-ease(d(on(27)?27:9)/10))*(-104)+drift(14,.13))+'px) rotate('+(drift(2,.086)+3)+'deg)',transformOrigin:'50% 45%'}}><Poster z={on(27)?pop(27)*(1.015+.048*prog(27,34)):pop(9)*(.94+.08*prog(9,20))} hit={on(29)}/></AbsoluteFill>}
 {!on(20)&&f<111&&pic('Escena_01',{height:412,objectFit:'cover',objectPosition:'top',opacity:1-ease((f-105)/6)})}
 {f>=106&&!on(20)&&title('PASO DEL COBRE  •  1899',232,77,gold,{opacity:ease((f-106)/6)})}
 {on(23)&&cash}
 {on(20)&&!on(27)&&<div style={{...panel,...layer(678,180,248,117),fontSize:77,color:red}}>1 / 0</div>}
 </>;
 else if(!on(42))scene=<>
 {!on(36)?anim(camera(1.115,drift(6,.16),drift(4,.44))):anim(camera(1.02+.045*prog(36,42),-5,0))}
 {!on(36)&&[238,245,252,259].map((a,i)=><React.Fragment key={i}>{dust(f-a,493+i*72,1630)}</React.Fragment>)}
 {cash}
 {on(36)&&title('CABALLO',332,116)}
 {on(39)&&title('$3',471,156,gold,{transform:'scale('+pop(39)+')'})}
 {on(40)&&title('FALTA $1',1176,119,'#ff6645',{transform:'rotate(-6deg) scale('+pop(40)+')'})}
 </>;
 else if(!on(61))scene=<>
 {anim({...camera(1.025+.047*pan(42,56)+.09*pan(56,61),0,38*pan(56,61)),filter:on(56)?'saturate('+(1-.75*ease(d(56)/5))+') hue-rotate('+(158*ease(d(56)/5))+'deg)':'none'},Math.min(f,435))}
 {on(56)&&<AbsoluteFill style={{boxShadow:'inset 0 0 '+(145+drift(49,.2))+'px 20px #67f9ff99'}}/>}
 {on(53)&&<div style={{...panel,...layer(152,1032,754,207),fontSize:81,borderColor:gold,transform:'scale('+pop(53)+')',paddingLeft:136,paddingTop:38}}><Can x={17} y={19}/>INVENTARIO</div>}
 {on(56)&&<>{title('Ⅱ  PAUSA',120,115,mint)}<div style={{...layer(945-310*(1-(1-prog(56,59))**3),770,200,64),background:'linear-gradient(#fff1ab,#ffbe38 47%,#ab4928)',borderRadius:'56px 12px 12px 56px',border:'7px solid '+ink,boxShadow:'69px 0 0 -22px #fff1ab'}}/></>}
 </>;
 else if(!on(76)){
 const count=Math.max(0,17-Math.floor(17*prog(67,70))), hp=Math.round(12+88*prog(67,70));
 scene=<>
 {anim(camera(1.02+.064*Math.sin(Math.PI*prog(61,76)),0,0))}
 {on(67)&&!on(71)&&Array.from({length:6},(_,i)=><div key={i} style={{...text,...layer(190+(i*411)%670,1150-(d(67)*25+i*133)%810,85,85),fontSize:95,color:mint}}>+</div>)}
 <div style={{...panel,...layer(88,128,858,127),fontSize:64,display:'flex',alignItems:'center',justifyContent:'space-evenly'}}><span style={{color:red}}>♥</span><div style={{width:520,height:50,background:'#603645'}}><div style={{width:hp+'%',height:50,background:hp<30?red:mint}}/></div>{hp}%</div>
 {!on(71)&&<div style={{...panel,...layer(150,975,747,265),borderColor:gold,transform:'rotate(-3deg)'}}><Can x={55} y={45} rot={Math.sin(f*.35)*5}/><div style={{fontSize:78,marginLeft:153,marginTop:25}}>FRIJOLES</div><div style={{fontSize:98,marginLeft:150,color:gold}}>× {count}</div></div>}
 {on(62)&&!on(67)&&<div style={{...layer(0,0,1080,1920),opacity:ease((d(62)+1)/3)*ease(-d(67)/4),transform:'translate('+(-126*(1-Math.cos((f-470)*Math.PI/8)))+'px,'+(-120*(1-Math.cos((f-470)*Math.PI/8)))+'px)'}}><Can x={728} y={944} rot={-32*(1-Math.cos((f-470)*Math.PI/8))}/></div>}
 {on(71)&&title('1 / 0',1088,157,gold)}
 </>}
 else if(!on(85))scene=<>
 {on(84)?anim(camera(1.05,11*Math.sin(jolt*.84)*kick(jolt,11),-26*kick(jolt,11)**2)):anim(camera(1.03,drift(5,.14),0))}
 {!on(84)&&<div style={{...layer(420,832,240,240),border:'10px solid #fffcdb',borderRadius:'50%',boxShadow:'0 0 0 6px '+ink,transform:'translate('+(-300*(1-pan(76,80))+drift(9,.12))+'px,'+(129*(1-pan(76,80))+drift(8,.11))+'px) scale('+(1.95-.95*pan(76,81))+')'}}>
 {[0,90,180,270].map(a=><div key={a} style={{...layer(105,-49,10,79),background:white,boxShadow:'0 0 0 4px '+ink,transformOrigin:'5px 159px',transform:'rotate('+a+'deg)'}}/>)}<div style={{...layer(96,96,28,28),borderRadius:'50%',background:red}}/></div>}
 {title(on(84)?'0 / 0':'1 / 0',165,114,gold)}
 {on(84)&&<AbsoluteFill style={{background:'#fff7bc',opacity:clamp(1-jolt/5)}}/>}
 </>;
 else if(!on(93))scene=<>
 {anim(camera(1.056,drift(16,.87)*(kick(age,18)+kick(d(90),14)),drift(13,1.08)*(kick(age,18)+kick(d(90),14))))}
 <Boom age={age*2.6}/>
 <Boom age={d(90)*3.6}/>
 <svg width={1080} height={1920} style={{position:'absolute'}}>{Array.from({length:58},(_,i)=>{
 const a=(age+i*3)%24/24,r=310+950*a, x=Math.cos(i*13.9), y=Math.sin(i*13.9);
 return <line key={i} x1={540+r*x} y1={960+r*y} x2={540+(r+155)*x} y2={960+(r+155)*y} stroke={i%2?gold:white} strokeWidth={i%6+2} opacity={(1-a)*.74}/>})}</svg>
 </>;
 else scene=<>
 {on(108)?anim(camera(1.02+.077*pan(108,117)+.038*ease((f-950)/34)),Math.min(f,959)):anim({...camera(1.05+.03*pan(93,108)),filter:'saturate(.68)'})}
 {!on(108)&&<AbsoluteFill style={{pointerEvents:'none'}}>{Array.from({length:16},(_,i)=><div key={i} style={{...layer(320+420*Math.sin(i*9.2),1140-(i*71+d(93)*4)%970,52+i*8,51+i*7),background:'#3f202e',opacity:.12,borderRadius:'50%',filter:'blur(16px)'}}/>)}</AbsoluteFill>}
 {!on(108)&&on(96)&&<div style={{...panel,...layer(84,168+drift(9,.095),894,365),borderColor:gold,transform:'scale('+(pop(96)+kick(d(105))*.13)+')',fontSize:76,paddingTop:50}}>
 {on(102)?'ÚLTIMA PARTIDA GUARDADA':'PARTIDA PERDIDA'}
 <div style={{marginTop:31,color:'#ff7049',fontSize:104}}>{on(105)?'HACE 3 HORAS':on(102)?'•••':'✕'}</div></div>}
 {on(108)&&title('¿QUIÉN ES ESE AMIGO?',151,86,gold,{opacity:1-ease((f-959)/9),transform:'scale('+pop(108)+')'})}
 {f>=frames-16&&<AbsoluteFill style={{clipPath:'inset(0 0 '+(100-100*ease((f-frames+16)/15))+'% 0)'}}>{pic('Escena_01')}</AbsoluteFill>}
 </>;
 return <AbsoluteFill style={{backgroundColor:ink,overflow:'hidden',boxSizing:'border-box'}}><Audio src={staticFile('mezcla_final.wav')}/>{scene}{f>0&&f<960&&(!on(56)||on(93))&&motes(26)}<Cap f={f} como={como}/></AbsoluteFill>
}
registerRoot(()=> <Composition id="PasoDelCobre" defaultProps={{como:true}} component={Juego} durationInFrames={frames} fps={30} width={1080} height={1920}/>);




