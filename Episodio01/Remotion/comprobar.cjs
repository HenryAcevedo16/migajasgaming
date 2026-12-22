const fs=require('fs');
const files=new Set(['Heroe.png','Escena_01.png','mezcla_final.wav']);
for(let i=0;i<985;i++){
  const f=i>=190&&i<237?130-(i-190):i>435&&i<470?435:Math.min(i,959);
  files.add('planos/v'+f+'.png');
  if(i<64) files.add('planos/b'+i+'.png');
}
const missing=[...files].filter(p=>!fs.existsSync('public/'+p));
console.log(files.size,'recursos,',missing.length,'ausentes');
if(missing.length){console.log(missing);process.exitCode=1;}
