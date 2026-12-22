// Golpes de zoom e interferencias sobre los fotogramas de Blender. Los tiempos salen de las palabras de la voz.
import React from 'react';
import {AbsoluteFill, Composition, Easing, interpolate, OffthreadVideo, random, registerRoot, staticFile, useCurrentFrame} from 'remotion';
import palabras from '../Audio/palabras.json';

const FPS = 30;
const t = (palabra, n = 0) => {
  const p = palabras.filter((q) => q.texto.toLowerCase().replace(/[.,:¿?¡!«»]/g, '') === palabra)[n];
  if (!p) throw new Error(`no está la palabra ${palabra} ${n}`);
  return Math.round(p.ini * FPS);
};

// [fotograma, ampliación, punto hacia el que se acerca]
const GOLPES = [
  [t('herobrine'), 0.12, '50% 38%'],
  [t('borró'), 0.1, '50% 35%'],
  [t('gritó'), 0.12, '40% 45%'],
  [t('eliminado'), 0.11, '50% 45%'],
];
// [fotograma, duración, fuerza en píxeles]
const INTERFERENCIAS = [
  [t('muerto') + 4, 9, 26],
  [t('textura') - 2, 8, 30],
  [t('nunca', 2) - 3, 9, 34],
  [t('eliminado') - 1, 8, 26],
  [t('cuadro', 1) + 1, 10, 40],
  [t('quieres') - 2, 7, 34],
];

const Efectos = () => {
  const f = useCurrentFrame();
  const golpe = GOLPES.find(([g]) => f >= g && f < g + 16);
  const escala = golpe
    ? 1 + golpe[1] * interpolate(f - golpe[0], [0, 2, 16], [0.5, 1, 0], {easing: Easing.out(Easing.quad), extrapolateRight: 'clamp'})
    : 1;
  const corte = INTERFERENCIAS.find(([g, d]) => f >= g && f < g + d);
  const g = corte ? corte[2] * (1 - (f - corte[0]) / corte[1]) : 0;
  const paso = Math.floor(f / 2); // las franjas cambian cada 2 fotogramas: se ven y no parpadean
  const video = <OffthreadVideo muted src={staticFile('base.mp4')} style={{width: '100%', height: '100%'}} />;
  return (
    <AbsoluteFill style={{backgroundColor: 'black', overflow: 'hidden'}}>
      <svg width="0" height="0" style={{position: 'absolute'}}>
        <filter id="rgb" x="0" y="0" width="100%" height="100%" colorInterpolationFilters="sRGB">
          <feColorMatrix in="SourceGraphic" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r" />
          <feColorMatrix in="SourceGraphic" values="0 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 1 0" result="gb" />
          <feOffset in="r" dx={g * 0.45} result="r2" />
          <feOffset in="gb" dx={-g * 0.45} result="gb2" />
          <feBlend in="r2" in2="gb2" mode="screen" />
        </filter>
      </svg>
      <AbsoluteFill style={{transform: `scale(${escala})`, transformOrigin: golpe ? golpe[2] : '50% 50%'}}>
        <AbsoluteFill style={{filter: g ? 'url(#rgb)' : undefined}}>{video}</AbsoluteFill>
        {g
          ? [0, 1, 2, 3, 4].map((i) => {
              const y = random(`y${paso}-${i}`) * 88;
              const alto = 2 + random(`h${paso}-${i}`) * 8;
              const dx = (random(`x${paso}-${i}`) - 0.5) * g * 7;
              return (
                <AbsoluteFill key={i} style={{clipPath: `inset(${y}% 0 ${100 - y - alto}% 0)`, transform: `translateX(${dx}px)`, filter: 'url(#rgb)'}}>
                  {video}
                </AbsoluteFill>
              );
            })
          : null}
      </AbsoluteFill>
      {g ? <AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, rgba(0,0,0,.28) 0 3px, transparent 3px 9px)', opacity: g / 40}} /> : null}
    </AbsoluteFill>
  );
};

registerRoot(() => <Composition id="Efectos" component={Efectos} durationInFrames={900} fps={FPS} width={1080} height={1920} />);
