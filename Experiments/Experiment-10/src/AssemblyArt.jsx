import React from 'react';
export default function AssemblyArt(){
 return <svg className="assembly-art" viewBox="0 0 620 360" role="img" aria-label="Illustration of a circular civic assembly building">
    <defs>
        <pattern id="dots" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#b9c9d5"/></pattern>
        <pattern id="windows" width="18" height="40" patternUnits="userSpaceOnUse"><rect x="4" y="3" width="9" height="28" rx="4" fill="#8099ac"/><path d="M8 5v25" stroke="#e8eef1" strokeWidth="1.5"/></pattern>
        <clipPath id="wall"><path d="M54 177 Q303 101 566 177 L566 266 Q313 345 54 266Z"/></clipPath>
    </defs>
    <circle cx="329" cy="157" r="140" fill="#e6edf1"/>
    <circle cx="329" cy="157" r="119" fill="none" stroke="#c6d4dc" strokeWidth="1"/>

    <path d="M37 285 Q291 365 590 285 M18 299 Q292 381 609 299" fill="none" stroke="#bacbd3" strokeWidth="2"/>
    <path d="M54 177 Q303 101 566 177 L566 266 Q313 345 54 266Z" fill="#c5d2d9" stroke="#7892a4" strokeWidth="2"/>
    
    <g clipPath="url(#wall)"><rect x="45" y="170" width="530" height="133" fill="url(#windows)"/>
    {[0,1,2].map(i=><path key={i} d={`M47 ${192+i*32} Q305 ${260+i*32} 573 ${192+i*32}`} fill="none" stroke="#e6ecef" strokeWidth="5"/>)}</g>
    
    <path d="M44 171 Q308 87 576 171 L566 185 Q311 110 54 185Z" fill="#e0e7eb" stroke="#7892a4" strokeWidth="2"/>
    <path d="M64 167 Q310 102 555 167" fill="none" stroke="#a1b5c1" strokeWidth="3"/>
    <path d="M54 266 Q308 342 566 266 L577 278 Q310 361 43 278Z" fill="#a5b9c4" stroke="#7892a4" strokeWidth="2"/>
    <path d="M306 119V52" stroke="#708b9d" strokeWidth="3"/>
    <path d="M308 53 Q329 44 351 55 V62 Q327 52 308 61Z" fill="#e58a24"/>
    <path d="M308 61 Q329 52 351 62 V69 Q327 59 308 68Z" fill="#fff"/>
    <path d="M308 68 Q329 59 351 69 V76 Q327 66 308 75Z" fill="#21865b"/>
    
    <g fill="#819b9b">{[28,42,579,595].map((x,i)=><g key={x}><path d={`M${x} 271v-24`} stroke="#819b9b" strokeWidth="3"/><ellipse cx={x} cy={246-(i%2)*5} rx="10" ry="17"/></g>)}</g>
    
    <path d="M64 104h42 M85 83v42 M72 91l26 26 M72 117l26-26" stroke="#c3d1d9" strokeWidth="1.5"/>
 </svg>
}
