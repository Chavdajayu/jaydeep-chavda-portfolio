"use strict";(self.webpackChunk_N_E=self.webpackChunk_N_E||[]).push([[2777],{22777:(e,t,a)=>{a.r(t),a.d(t,{cellFor:()=>l,createStripGL:()=>f});var r=a(83874);let o=`
precision highp float;
uniform vec2 uRes;      // canvas size (device px)
uniform float uCy;      // strip centre line y (device px, from the top)
uniform float uSh;      // card height
uniform float uCw;      // card width
uniform float uGap;
uniform float uFlat;    // half-width of the flat zone (device px): centre cards + the gap after them
uniform float uOff;     // strip translate x (device px, ≤ 0)
uniform float uN;       // number of cards
uniform vec2 uGrid;     // atlas columns, rows
uniform sampler2D uTex;

const float STRETCH = 2.2; // horizontal magnification growth across the side zone
const float FLARE = 0.55;  // extra height at the screen edge (\xd7)
const float BLUR = 0.22;   // max horizontal blur at the edge (\xd7 card width)

// one card sample at strip position s (device px from the strip origin), vertical v (0…1 inside the card)
vec4 card(float s, float v){
  float pitch = uCw + uGap;
  float p = s - uOff;
  float idx = floor(p / pitch);
  float local = p - idx * pitch;
  if (local > uCw || v < 0. || v > 1.) return vec4(0.);
  float i = mod(idx, uN);
  float col = mod(i, uGrid.x), row = floor(i / uGrid.x);
  vec2 uv = vec2((col + local / uCw) / uGrid.x, (row + v) / uGrid.y);
  return vec4(texture2D(uTex, uv).rgb, 1.);
}

void main(){
  vec2 fc = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y);
  float hw = uRes.x * .5;
  float dx = fc.x - hw;
  float side = sign(dx);
  float wd = max(hw - uFlat, 1.);                 // side zone width
  float e = max(abs(dx) - uFlat, 0.);
  float t = clamp(e / wd, 0., 1.);                // 0 at the zone border → 1 at the screen edge

  // horizontal: 1:1 in the flat zone, then magnified (ds/dx = 1 / (1 + a t\xb2)) → s = border + ∫
  float sa = sqrt(STRETCH);
  float s = hw + side * (min(abs(dx), uFlat) + wd / sa * atan(sa * e / wd));

  // vertical: taller toward the edge (the curve)
  float sy = 1. + FLARE * t * t;
  float v = (fc.y - uCy) / (uSh * sy) + .5;

  vec4 acc;
  if (t <= 0.) {
    acc = card(s, v);                              // flat zone: one sharp sample
  } else {
    // soft horizontal blur (9 taps along the strip), growing toward the edge
    float bl = BLUR * uCw * pow(t, 1.4);
    acc = vec4(0.);
    float wsum = 0.;
    for (int k = -4; k <= 4; k++){
      float fk = float(k);
      float w = 1. - abs(fk) / 5.;
      acc += card(s + fk * bl * .25, v) * w;
      wsum += w;
    }
    acc /= wsum;
    // curved top / bottom edges feather to transparent (never to grey)
    float f = .002 + .07 * t;
    acc *= smoothstep(0., f, v) * smoothstep(1., 1. - f, v);
  }

  // fade into the page over the outer part of the side zone
  float a = acc.a * (1. - smoothstep(.45, 1., t));
  gl_FragColor = vec4(acc.rgb * a, a);           // premultiplied (colour is opaque image colour)
}`,A=null,i=new Map,l=(e,t)=>Math.min(960,Math.max(320,16*Math.ceil(e*t/16)));async function n(e,t,a){var o;let l=await (o=t<=640?640:960,!i.has(o)&&i.set(o,(A??=new Promise(e=>{let t=new Image;t.onload=()=>e(t.width>0),t.onerror=()=>e(!1),t.src="data:image/avif;base64,AAAAHGZ0eXBhdmlmAAAAAG1pZjFhdmlmbWlhZgAAANZtZXRhAAAAAAAAACFoZGxyAAAAAAAAAABwaWN0AAAAAAAAAAAAAAAAAAAAACJpbG9jAAAAAERAAAEAAQAAAAAA+gABAAAAAAAAAB0AAAAjaWluZgAAAAAAAQAAABVpbmZlAgAAAAABAABhdjAxAAAAAA5waXRtAAAAAAABAAAAVmlwcnAAAAA4aXBjbwAAAAxhdjFDgSACAAAAABRpc3BlAAAAAAAAAAEAAAABAAAAEHBpeGkAAAAAAwgICAAAABZpcG1hAAAAAAAAAAEAAQOBAgMAAAAlbWRhdBIACgc4AAaQENBpMhAZQmMEwAA0AACQQM6Xt10S"})).then(t=>Promise.all(e.map(e=>new Promise((a,A)=>{let i=new Image;i.decoding="async",i.onload=()=>a(i),i.onerror=A,i.src=(0,r.Hj)(e,o,t?"avif":"webp")}))))),i.get(o)),n=Math.round(.75*t),f=Math.max(1,Math.min(4,Math.floor(a/t))),c=Math.ceil(e.length/f),h=document.createElement("canvas");h.width=f*t,h.height=c*n;let d=h.getContext("2d");return d.imageSmoothingEnabled=!0,d.imageSmoothingQuality="high",l.forEach((e,a)=>{let r=Math.max(t/e.naturalWidth,n/e.naturalHeight),o=e.naturalWidth*r,A=e.naturalHeight*r,i=a%f*t,l=Math.floor(a/f)*n;d.save(),d.beginPath(),d.rect(i,l,t,n),d.clip(),d.drawImage(e,i+(t-o)/2,l+(n-A)/2,o,A),d.restore()}),{canvas:h,cols:f,rows:c,cell:t}}async function f(e,t,a,r){let A=e.getContext("webgl",{premultipliedAlpha:!0,alpha:!0,antialias:!1});if(!A)return null;let i=(e,t)=>{let a=A.createShader(e);if(A.shaderSource(a,t),A.compileShader(a),!A.getShaderParameter(a,A.COMPILE_STATUS))throw Error(A.getShaderInfoLog(a)??"shader");return a},f=A.createProgram();if(A.attachShader(f,i(A.VERTEX_SHADER,"attribute vec2 p; void main(){ gl_Position = vec4(p, 0., 1.); }")),A.attachShader(f,i(A.FRAGMENT_SHADER,o)),A.linkProgram(f),!A.getProgramParameter(f,A.LINK_STATUS))return null;A.useProgram(f);let c=A.createBuffer();A.bindBuffer(A.ARRAY_BUFFER,c),A.bufferData(A.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),A.STATIC_DRAW);let h=A.getAttribLocation(f,"p");A.enableVertexAttribArray(h),A.vertexAttribPointer(h,2,A.FLOAT,!1,0,0);let d=A.getParameter(A.MAX_TEXTURE_SIZE),u=Math.min(window.devicePixelRatio||1,2),s=await n(t,l(a,u),d),m=A.createTexture();A.bindTexture(A.TEXTURE_2D,m),A.pixelStorei(A.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!1),A.texParameteri(A.TEXTURE_2D,A.TEXTURE_MIN_FILTER,A.LINEAR),A.texParameteri(A.TEXTURE_2D,A.TEXTURE_MAG_FILTER,A.LINEAR),A.texParameteri(A.TEXTURE_2D,A.TEXTURE_WRAP_S,A.CLAMP_TO_EDGE),A.texParameteri(A.TEXTURE_2D,A.TEXTURE_WRAP_T,A.CLAMP_TO_EDGE);let g={res:A.getUniformLocation(f,"uRes"),cy:A.getUniformLocation(f,"uCy"),sh:A.getUniformLocation(f,"uSh"),cw:A.getUniformLocation(f,"uCw"),gap:A.getUniformLocation(f,"uGap"),flat:A.getUniformLocation(f,"uFlat"),off:A.getUniformLocation(f,"uOff"),n:A.getUniformLocation(f,"uN"),grid:A.getUniformLocation(f,"uGrid")};A.uniform1f(g.n,t.length);let p=0,w=0,E=!1,x=!1,v=e=>{A.bindTexture(A.TEXTURE_2D,m),A.texImage2D(A.TEXTURE_2D,0,A.RGB,A.RGB,A.UNSIGNED_BYTE,e.canvas),A.uniform2f(g.grid,e.cols,e.rows),p=e.cell};v(s);let T=e=>{w=e,E||x||e<=1.15*p&&e>=.75*p||(E=!0,n(t,e,d).then(e=>{x||(v(e),r())}).catch(()=>{}).finally(()=>{E=!1,x||w===e||T(w)}))},R=1;return{resize(t,a,r,o,i,n){T(l(r,R=Math.min(window.devicePixelRatio||1,2))),e.width=Math.round(t*R),e.height=Math.round(a*R),A.viewport(0,0,e.width,e.height),A.uniform2f(g.res,e.width,e.height),A.uniform1f(g.cy,e.height/2),A.uniform1f(g.sh,o*R),A.uniform1f(g.cw,r*R),A.uniform1f(g.gap,i*R),A.uniform1f(g.flat,(n/2*r+Math.ceil(n/2)*i)*R)},render(e){A.uniform1f(g.off,e*R),A.drawArrays(A.TRIANGLE_STRIP,0,4)},destroy(){x=!0,A.deleteTexture(m),A.deleteBuffer(c),A.deleteProgram(f),A.getExtension("WEBGL_lose_context")?.loseContext()}}}}}]);