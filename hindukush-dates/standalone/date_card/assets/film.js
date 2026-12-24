'use strict';
/* The date card as a film. film.draw(t) paints the picture of second t on the canvas. Nothing depends on the picture before it, so the
   frames can be made in any order and by several browsers at once. All places are pixels of the 1080 x 1080 card. */
async function makeFilm(canvas, D) {
  const S = canvas.width, PX = S/1080, K = D.scale, M = D.measures;
  const gl = canvas.getContext('webgl2', {alpha: false, antialias: false, depth: false, preserveDrawingBuffer: true});
  if (!gl) throw new Error('This browser has no WebGL 2');
  gl.getExtension('EXT_color_buffer_float');

  // ------------------------------------------------------------------------------------------------ the course of the film, in seconds
  const T = {
    dawn: [-1.6, 2.7],                                       // the first light runs down from the summits to one contour line ...
    dusk: [2.8, 3.55],                                       // ... and draws back to the summit when the mountains become a map
    flag: .5,                                                // the banner of the logo unfurls on Noshaq
    rise: [1.35, 3.75],                                      // the camera climbs until it looks straight down: the mountains become the map
    logo: [3.1, 4.05],                                       // the banner flies to its place above the letters
    line: [3.62, 4.45], tight: 4.28,                         // the contour line is pulled tight and rings like a string
    name: 4.36,                                              // the weekday grows out of it
    hem: [4.82, 5.14],                                       // the cloth is laid round the line, still rolled up ...
    fall: 5.18,                                              // ... and falls open
    count: {solar: [6.05, 7.05], lunar: [6.1, 7.6], greg: [6.15, 7.8]},   // the days of the month, one by one
    strip: [7.35, 7.95], foot: 7.55,
    calm: [D.rest-1.2, D.rest]                               // the wind dies down: the last picture is the card itself
  };

  // ------------------------------------------------------------------------------------------------ small mathematics
  const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a+(b-a)*k;
  const part = (t, a, b) => clamp((t-a)/(b-a)), soft = x => x*x*(3-2*x), smooth = (t, a, b) => soft(part(t, a, b));
  const out = (x, n = 3) => 1-(1-x)**n, inOut = (x, n = 3) => x < .5 ? (2*x)**n/2 : 1-(2-2*x)**n/2;
  const swing = (t, beats, fade) => t <= 0 ? 0 : Math.exp(-fade*t)*Math.sin(2*Math.PI*beats*t);       // a pluck that dies away
  const settle = (t, beats, fade) => {                       // 0 -> 1 like a weight on a spring
    if (t <= 0) return 0;
    const w = 2*Math.PI*beats;
    return 1-Math.exp(-fade*t)*(Math.cos(w*t)+fade/w*Math.sin(w*t)); };
  const track = (t, keys) => {                               // a curve through [time, value, speed]
    let i = 0;
    while (i < keys.length-2 && t > keys[i+1][0]) i++;
    const [t0, v0, m0] = keys[i], [t1, v1, m1] = keys[i+1], d = t1-t0, s = clamp((t-t0)/d), q = s*s, c = q*s;
    return (2*c-3*q+1)*v0+(c-2*q+s)*d*m0+(3*q-2*c)*v1+(c-q)*d*m1; };
  const wave = (x, seed) => .5*Math.sin(x+seed)+.3*Math.sin(2.17*x+seed*2.3+1)+.2*Math.sin(3.71*x+seed*4.1+2);    // a smooth, irregular wave
  const rgb = c => [1, 3, 5].map(i => parseInt(c.slice(i, i+2), 16)/255);
  const rgba = (c, a = c.length > 7 ? parseInt(c.slice(7), 16)/255 : 1) => [...rgb(c), a];
  const gx = x => 540+(x-540)*K, gy = y => 341+(y-341)*K;    // place in the weekday group -> place on the card

  // ------------------------------------------------------------------------------------------------ WebGL, kept short
  const HEAD = '#version 300 es\nprecision highp float;precision highp int;precision highp sampler2D;\n';
  function program(vs, fs, names = []) {
    const p = gl.createProgram();
    for (const [kind, text] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
      const s = gl.createShader(kind);
      gl.shaderSource(s, HEAD+text); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)+text);
      gl.attachShader(p, s); }
    names.forEach((n, i) => gl.bindAttribLocation(p, i, n));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const at = {};
    for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; at[n] = gl.getUniformLocation(p, n); }
    return {p, at}; }
  function use(q, values) {
    gl.useProgram(q.p);
    let unit = 0;
    for (const [n, v] of Object.entries(values)) {
      const at = q.at[n];
      if (at === undefined) continue;
      if (typeof v === 'number') gl.uniform1f(at, v);
      else if (v instanceof WebGLTexture) { gl.activeTexture(gl.TEXTURE0+unit); gl.bindTexture(gl.TEXTURE_2D, v); gl.uniform1i(at, unit++); }
      else gl[`uniform${v.length}fv`](at, v); } }
  function texture(w, h, format, type, inside, data = null, filter = gl.LINEAR) {
    const t = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t);
    if (data instanceof HTMLImageElement) gl.texImage2D(gl.TEXTURE_2D, 0, inside, format, type, data);
    else gl.texImage2D(gl.TEXTURE_2D, 0, inside, w, h, 0, format, type, data);
    for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, filter], [gl.TEXTURE_MAG_FILTER, filter]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    return t; }
  const KINDS = {rgba8: [gl.RGBA, gl.UNSIGNED_BYTE, gl.RGBA8], rgb10: [gl.RGBA, gl.UNSIGNED_INT_2_10_10_10_REV, gl.RGB10_A2], half: [gl.RGBA, gl.HALF_FLOAT, gl.RGBA16F]};
  function target(w, h, kind, samples = 0) {                 // something to paint on; samples: 1 = it has a depth, 4 = its edges are smooth as well
    const [format, type, inside] = KINDS[kind], tex = texture(w, h, format, type, inside), fb = gl.createFramebuffer(), o = {w, h, tex, fb, ms: null, deep: samples > 0};
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
    const more = (at, format, n) => { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, format, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, at, gl.RENDERBUFFER, r); };
    if (samples > 1) { o.ms = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, o.ms); more(gl.COLOR_ATTACHMENT0, inside, samples); }
    if (samples) more(gl.DEPTH_ATTACHMENT, gl.DEPTH_COMPONENT24, samples > 1 ? samples : 0);
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw new Error('This browser cannot paint on '+kind);
    return o; }
  let region = null;                                         // [left, top, right, bottom]: only this part of the picture is painted
  function onto(o, clear) {
    if (region && o && o.whole) { const [a, b, c, d] = region.map(v => Math.round(v*PX)); gl.enable(gl.SCISSOR_TEST); gl.scissor(a, S-d, c-a, d-b); } else gl.disable(gl.SCISSOR_TEST);
    gl.bindFramebuffer(gl.FRAMEBUFFER, o ? o.ms || o.fb : null);
    gl.viewport(0, 0, o ? o.w : S, o ? o.h : S);
    if (clear) { gl.depthMask(true); gl.clearColor(...clear); gl.clear(gl.COLOR_BUFFER_BIT | (o && o.deep ? gl.DEPTH_BUFFER_BIT : 0)); } }
  function finish(o) {
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, o.ms); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, o.fb);
    gl.blitFramebuffer(0, 0, o.w, o.h, 0, 0, o.w, o.h, gl.COLOR_BUFFER_BIT, gl.NEAREST); }
  const over = () => { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); };          // all colours are premultiplied
  const empty = gl.createVertexArray();
  function screen(q, values) { gl.disable(gl.DEPTH_TEST); gl.bindVertexArray(empty); use(q, values); gl.drawArrays(gl.TRIANGLES, 0, 3); }
  const FULL = 'out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0,1);}';
  const NAVY = `vec3 hex(int c){return vec3(float(c>>16),float((c>>8)&255),float(c&255))/255.;}
    vec3 navy(vec2 p){float r=distance(p,vec2(540,430))/820.;return r<.55?mix(hex(0x04285A),hex(0x021E45),r/.55):mix(hex(0x021E45),hex(0x011531),min((r-.55)/.45,1.));}`;

  // ------------------------------------------------------------------------------------------------ pictures
  const load = async src => { const im = new Image(); im.src = src; await im.decode(); return im; };
  const [sheetImage, landImage] = await Promise.all([load(D.images.sheet), load(D.images.terrain)]);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
  const sheet = texture(0, 0, gl.RGBA, gl.UNSIGNED_BYTE, gl.RGBA8, sheetImage);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);

  const CARD = [0, 0, 1080, 1080];                           // the part of the card that is seen; flight() below moves it by parts of a pixel
  const sprite = program(`uniform vec4 box,src,view,turn,shift;out vec2 uv,rest,at;
    void main(){vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1);rest=box.xy+c*box.zw;uv=src.xy+c*src.zw;
      at=mat2(turn)*(rest-shift.xy)+shift.xy+shift.zw;vec2 n=(at-view.xy)/view.zw*2.-1.;gl_Position=vec4(n.x,-n.y,0,1);}`,
    `in vec2 uv,rest,at;out vec4 o;uniform sampler2D tex;uniform float alpha;uniform vec4 cut,hold,win,ink;uniform vec2 far;
    void main(){vec4 c=texture(tex,uv)*alpha;
      if(cut.w>0.)c*=smoothstep(-.5,.5,(dot(cut.xy,rest)-cut.z)/cut.w);
      if(hold.w>0.)c*=smoothstep(-.5,.5,(dot(hold.xy,at)-hold.z)/hold.w);
      if(win.z>0.)c*=smoothstep(0.,1.,(at.y-win.x)/win.z)*smoothstep(0.,1.,(win.y-at.y)/win.w);
      if(far.y>0.)c*=smoothstep(-.5,.5,(far.x-dot(abs(rest-ink.xy),ink.zw))/far.y);
      o=c;}`);
  /* one piece of the card, with o = move [x, y]; zoom [x, y] about pivot; alpha; piece = only this rectangle of it; view = the part of the card
     that is painted on; and what hides a part of it:
     cut [nx, ny, d, softness] keeps the side where nx·x+ny·y > d and moves with the piece, hold is the same but fixed on the card,
     win [top, bottom, softness, softness] is a window that stands still, ink [x, y, kx, ky] with far [distance, softness] grows from a point */
  const WHOLE = {view: CARD, alpha: 1, turn: [1, 0, 0, 1], shift: [0, 0, 0, 0], cut: [0, 0, 0, 0], hold: [0, 0, 0, 0], win: [0, 0, 0, 0], ink: [0, 0, 0, 0], far: [0, 0]};
  const stamp = values => { gl.bindVertexArray(empty); use(sprite, {...WHOLE, ...values}); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
  function piece(name, {move = [0, 0], zoom = [1, 1], pivot, piece: part, ...more} = {}) {
    let [x, y, w, h, u, v] = D.pieces[name];
    if (more.alpha === 0) return;
    if (part) { u += part[0]-x; v += part[1]-y; [x, y, w, h] = part; }
    stamp({box: [x, y, w, h], src: [u/D.sheet[0], v/D.sheet[1], w/D.sheet[0], h/D.sheet[1]], turn: [zoom[0], 0, 0, zoom[1]], shift: [...(pivot || [x+w/2, y+h/2]), ...move], tex: sheet, ...more}); }

  // coloured shapes without a picture: triangles collected in one list
  const flat = program('in vec2 at;in vec4 color;uniform vec4 view;out vec4 c;void main(){vec2 n=(at-view.xy)/view.zw*2.-1.;gl_Position=vec4(n.x,-n.y,0,1);c=vec4(color.rgb*color.a,color.a);}',
    'in vec4 c;out vec4 o;void main(){o=c;}', ['at', 'color']);
  const shapes = {list: [], vao: gl.createVertexArray(), buffer: gl.createBuffer()};
  gl.bindVertexArray(shapes.vao); gl.bindBuffer(gl.ARRAY_BUFFER, shapes.buffer);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 24, 8);
  const quad = (a, b, c, d, color) => { for (const p of [a, b, c, a, c, d]) shapes.list.push(p[0], p[1], ...color); };
  function paintShapes() {
    if (!shapes.list.length) return;
    gl.bindVertexArray(shapes.vao); gl.bindBuffer(gl.ARRAY_BUFFER, shapes.buffer); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(shapes.list), gl.DYNAMIC_DRAW);
    use(flat, {view: CARD}); gl.drawArrays(gl.TRIANGLES, 0, shapes.list.length/6);
    shapes.list = []; }

  // ------------------------------------------------------------------------------------------------ the mountains
  const L = D.terrain, METRES = 799/1080*37.5;               // metres in one pixel of the card
  const place = (x, y) => [x*METRES-15000, 15000-y*METRES];  // place on the card -> metres east and north of its middle
  const land = (() => {
    const c = document.createElement('canvas');
    c.width = landImage.width; c.height = landImage.height;
    const g = c.getContext('2d', {willReadFrequently: true, colorSpace: 'srgb'});
    g.drawImage(landImage, 0, 0);
    const d = g.getImageData(0, 0, c.width, c.height).data, W = c.width, N = L.near, F = L.far;
    const height = (x, y) => { const i = (y*W+x)*4; return L.low+(d[i]*256+d[i+1])/65535*(L.high-L.low); };
    const axis = (a, step, n, b, wide, m) => {               // close lines in the middle, wide ones outside
      const v = [], end = a+(n-1)*step;
      for (let i = 0; i < m; i++) if (b+i*wide < a-wide/2) v.push(b+i*wide);
      for (let i = 0; i < n; i++) v.push(a+i*step);
      for (let i = 0; i < m; i++) if (b+i*wide > end+wide/2) v.push(b+i*wide);
      return v; };
    const X = axis(N.x, N.step, N.nx, F.x, F.step, F.nx), Y = axis(N.y, N.step, N.ny, F.y, F.step, F.ny), nx = X.length, ny = Y.length;
    const read = (x, y, G, down) => {
      let a = clamp((x-G.x)/G.step, 0, G.nx-1.001), b = clamp((y-G.y)/G.step, 0, G.ny-1.001);
      const i = a|0, j = b|0; a -= i; b -= j;
      return mix(mix(height(i, down+j), height(i+1, down+j), a), mix(height(i, down+j+1), height(i+1, down+j+1), a), b); };
    const A = new Float32Array(nx*ny*8), east = N.x+(N.nx-1)*N.step, south = N.y+(N.ny-1)*N.step;
    for (let j = 0, k = 0; j < ny; j++) for (let i = 0; i < nx; i++, k += 8) {
      const x = X[i], y = Y[j], near = Math.min(x-N.x, east-x, y-N.y, south-y), f = near >= 900 ? 0 : read(x, y, F, 2*N.ny), w = clamp(near/900);
      A[k] = x; A[k+1] = -y;
      A[k+2] = near < 0 ? f : mix(f, read(x, y, N, 0), w); A[k+3] = near < 0 ? f : mix(f, read(x, y, N, N.ny), w); }
    for (let j = 0, k = 0; j < ny; j++) for (let i = 0; i < nx; i++, k += 8) {           // slopes to the east and to the north
      const l = i ? k-8 : k, r = i < nx-1 ? k+8 : k, a = j ? k-8*nx : k, b = j < ny-1 ? k+8*nx : k;
      for (const q of [2, 3]) { A[k+q*2] = (A[r+q]-A[l+q])/(A[r]-A[l]); A[k+q*2+1] = (A[a+q]-A[b+q])/(A[a+1]-A[b+1]); } }
    const tiles = [], I = new Uint32Array((nx-1)*(ny-1)*6), size = 48;                    // drawn tile by tile, so that what is out of sight can be left out
    let q = 0;
    for (let v = 0; v < ny-1; v += size) for (let u = 0; u < nx-1; u += size) {
      const first = q, x1 = Math.min(u+size, nx-1), y1 = Math.min(v+size, ny-1);
      let low = 1e9, high = -1e9;
      for (let j = v; j < y1; j++) for (let i = u; i < x1; i++) {
        const a = j*nx+i;
        I[q++] = a; I[q++] = a+1; I[q++] = a+nx; I[q++] = a+1; I[q++] = a+nx+1; I[q++] = a+nx; }
      for (let j = v; j <= y1; j++) for (let i = u; i <= x1; i++) { const h = A[(j*nx+i)*8+2]; if (h < low) low = h; if (h > high) high = h; }
      tiles.push({first, count: q-first, box: [X[u], X[x1], -Y[y1], -Y[v], low-60, high+60]}); }
    const vao = gl.createVertexArray();
    gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, A, gl.STATIC_DRAW);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, I, gl.STATIC_DRAW);
    for (let i = 0; i < 4; i++) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 2, gl.FLOAT, false, 32, 8*i); }
    let top = [0, 0, 0];                                     // Noshaq, the highest mountain of Afghanistan
    const [ex, ny0] = place(434, 191);
    for (let j = 0; j < N.ny; j++) for (let i = 0; i < N.nx; i++) {
      const x = N.x+i*N.step, y = -(N.y+j*N.step);
      if (Math.hypot(x-ex, y-ny0) < 1100) { const h = height(i, j); if (h > top[2]) top = [x, y, h]; } }
    return {vao, tiles, top}; })();

  const hills = program(`in vec2 p,h,gd,gs;uniform vec3 eye,R,U,F,eye2,R2,U2,F2;uniform vec4 view;uniform float f,relief,relief2,detail,px;out float vh,vd,face;out vec2 vp,vg,way,steep;
    void main(){vh=mix(h.y,h.x,detail);vg=mix(gs,gd,detail);vp=p;vec3 q=vec3(p,(vh-3000.)*relief)-eye;float d=dot(q,F);vd=length(q);
      vec3 q2=vec3(p,(vh-3000.)*relief2)-eye2;vec2 s=vec2(dot(q,R),dot(q,U))/max(d,200.);
      way=(vec2(dot(q2,R2),dot(q2,U2))/max(dot(q2,F2),200.)-s)*f*540.*px;                                 // how far this point moves in the picture
      vec3 a=vec3(1,0,vg.x*relief),b=vec3(0,1,vg.y*relief);vec2 u=vec2(dot(a,R),dot(a,U))-s*dot(a,F),v=vec2(dot(b,R),dot(b,U))-s*dot(b,F);
      face=u.x*v.y-u.y*v.x;steep=vec2(vg.x*v.y-vg.y*u.y,vg.y*u.x-vg.x*v.x)/max(face,.03)*max(d,200.)/(f*540.*px);   // metres of height in one pixel
      face*=max(d,200.)/max(-q.z,.02*d);                                                                     // how open the slope lies to the eye: 1 = like level ground, 0 = seen from the edge
      gl_Position=vec4(dot(q,R)*f-view.x/540.*d,dot(q,U)*f+view.y/540.*d,(d*140200.-2.*140000.*200.)/139800.,d);}`,
    `in float vh,vd,face;in vec2 vp,vg,way,steep;out vec4 o;uniform float px,dawn,rim,sunny,calm,fog,mark,ring,ringon;uniform vec2 top;${NAVY}
    // a line d pixels away and 2h wide, which moves m pixels while the shutter is open
    float stripe(float d,float h,float m){return (1.-smoothstep(abs(h-m*.5)-.5,h+m*.5+.5,d))*min(1.,2.*h/max(m,.001));}
    void main(){
      vec2 at=vec2(gl_FragCoord.x,0.)/px;at.y=1080.-gl_FragCoord.y/px;vec3 g=navy(at);
      float sum=abs(steep.x)+abs(steep.y)+.01,fw=fwidth(vh)+1e-4,fh=min(clamp(sum,.6*fw,1.7*fw),2.5*sum+6.),lv=vh/150.,w=fh/150.,n=floor(lv+.5),d=abs(lv-n)/w,m=abs(dot(steep,way))/sum;bool bold=mod(n,7.)<.5;float up=clamp((vh-2300.)/5200.,0.,1.);
      float half_=(bold?.95:.5)*mix(1.12,1.,calm)*px,a=stripe(d,half_,m);a=mix(a,min((bold?1.9:1.)*w*px,.8),smoothstep(.2,.5,w*(1.+.3*m)));
      float seen=smoothstep(.12,.45,face);a*=seen;                                                      // no lines on slopes that turn away
      // light of the rising sun, low in the south-east
      vec3 nn=normalize(vec3(-vg*1.75,1.)),sun=vec3(.843,-.448,.297);float li=dot(nn,sun),lit=smoothstep(.02,.7,li);
      vec3 fill=mix(hex(0x010F2A),hex(0x0C3C8A),lit*(.3+.7*up)+.05*up);
      vec3 line=mix(hex(0x1A4793),hex(0x5C88EA),up*.75+.25*lit);
      // it runs down from the summits; its lower edge is a contour line itself, and every step of the map has its own tone
      float on=smoothstep(-.5-.5*m,.5+.5*m,(vh-dawn)/fh)*smoothstep(.08,.26,li)*sunny,high=clamp((floor(lv)*150.-dawn+150.)/1100.,0.,1.);
      vec3 gold=mix(hex(0xEE7C00),hex(0xFFB71A),high)*(.82+.24*smoothstep(.15,.85,li));
      fill=mix(fill,g,calm);line=mix(line,bold?hex(0x072853):hex(0x05234D),calm);
      fill=mix(fill,gold,on);line=mix(line,mix(hex(0xFFC54A),hex(0xFFE3A6),high),on);
      vec3 c=mix(fill,line,a*mix(bold?1.:.72,1.,calm));
      // a ring that runs over the map
      float far=distance(vp,top),rg=exp(-pow((far-ring)/1100.,2.))*ringon;c=mix(c,hex(0x8FB2FF),a*rg*.8);
      // the contour line that will carry the weekday
      c=mix(c,mix(hex(0xFFE3A6),vec3(1),mark),stripe(abs(vh-rim)/fh,1.5*px,m)*max(mark,.9*sunny)*(1.-smoothstep(13500.,16500.,far))*seen);
      c=mix(c,g*.82,(1.-exp(-pow(vd/fog,2.4)))*(1.-calm));
      o=vec4(c,1);}`, ['p', 'h', 'gd', 'gs']);

  const FOV = 34, LENS = 1/Math.tan(FOV*Math.PI/360), HIGH = 540*METRES*LENS;
  const dot3 = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  function camera(t) {                                       // where the camera stands and how high the mountains rise
    const [a, b] = T.rise, [sx, sn] = land.top, D2R = Math.PI/180;
    const head = track(t, [[0, 252, 7], [a, 262, 9], [b, 360, 0]])*D2R, tilt = track(t, [[0, 12.5, 1], [a, 14.5, 4], [b, 90, 0]])*D2R;
    const relief = mix(1.62, 0, inOut(part(t, a+.55, b), 2)), go = inOut(part(t, a, b-.05), 2.4);
    const dist = Math.exp(track(t, [[0, Math.log(17200), -.03], [a, Math.log(16200), .0], [b, Math.log(HIGH), 0]]));
    const mid = [mix(sx, 0, go), mix(sn, 0, go), mix(5650, 3000, go)], at = [mid[0], mid[1], (mid[2]-3000)*relief];
    const F = [Math.sin(head)*Math.cos(tilt), Math.cos(head)*Math.cos(tilt), -Math.sin(tilt)], U = [Math.sin(head)*Math.sin(tilt), Math.cos(head)*Math.sin(tilt), Math.cos(tilt)];
    const R = [F[1]*U[2]-F[2]*U[1], F[2]*U[0]-F[0]*U[2], F[0]*U[1]-F[1]*U[0]], eye = at.map((v, i) => v-F[i]*dist);
    const see = (x, n, h) => { const q = [x-eye[0], n-eye[1], (h-3000)*relief-eye[2]], d = dot3(q, F); return [540+540*dot3(q, R)*LENS/d, 540-540*dot3(q, U)*LENS/d, d]; };
    return {eye, R, U, F, relief, see}; }
  const landscape = target(S, S, 'rgb10', 4), quick = target(S, S, 'rgb10', 1);
  const sky = program(FULL, `out vec4 o;uniform float px,light;${NAVY}void main(){vec2 at=gl_FragCoord.xy/px;at.y=1080.-at.y;o=vec4(navy(at)*light,1);}`);
  function paintLand(t, on, open) {                          // open = how long the shutter is open: the lines of the map leave a trace as long as their way in this time
    const cam = camera(t), next = camera(t+open), calm = smooth(t, T.rise[1]-.75, T.rise[1]+.1), light = mix(7560, L.level, inOut(part(t, ...T.dawn), 1.35));
    onto(on, [0, 0, 0, 1]); gl.disable(gl.BLEND);
    screen(sky, {px: PX, light: mix(.82, 1, calm)});
    gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.depthFunc(gl.LESS); gl.bindVertexArray(land.vao);
    use(hills, {view: CARD, eye: cam.eye, R: cam.R, U: cam.U, F: cam.F, eye2: next.eye, R2: next.R, U2: next.U, F2: next.F, f: LENS, relief: cam.relief, relief2: next.relief, detail: 1-smooth(t, T.rise[0]+.5, T.rise[1]-.2), px: PX,
      dawn: t < T.dusk[0] ? light : mix(L.level, 7600, smooth(t, ...T.dusk)), rim: light, sunny: 1-smooth(t, T.dusk[1]-.1, T.dusk[1]), calm, fog: 62000, top: land.top.slice(0, 2),
      mark: smooth(t, T.dawn[1]-.45, T.dawn[1]+.15), ring: mix(500, 26000, part(t, 1.5, 3.4)), ringon: smooth(t, 1.5, 1.7)*(1-smooth(t, 2.8, 3.4))});
    for (const {first, count, box} of land.tiles) {
      let out = 63;
      for (let i = 0; i < 8; i++) {
        const q = [box[i&1]-cam.eye[0], box[2+(i>>1&1)]-cam.eye[1], (box[4+(i>>2)]-3000)*cam.relief-cam.eye[2]], x = dot3(q, cam.R)*LENS, y = dot3(q, cam.U)*LENS, d = dot3(q, cam.F);
        out &= (x > d)|(x < -d)<<1|(y > d)<<2|(y < -d)<<3|(d < 200)<<4|(d > 140000)<<5; }
      if (!out) gl.drawElements(gl.TRIANGLES, count, gl.UNSIGNED_INT, first*4); }
    gl.disable(gl.DEPTH_TEST); if (on.ms) finish(on); }

  // ------------------------------------------------------------------------------------------------ the ground of the card; rings of sound run over its map
  const ground = program(FULL, `out vec4 o;uniform sampler2D tex;uniform vec4 over_,map_;uniform vec2 sheetsize;uniform vec4 string;uniform float px,ring,wide,ringon;${NAVY}
    vec4 look(vec4 p,vec2 at){return texture(tex,(p.xy+at)/sheetsize);}
    void main(){vec2 at=gl_FragCoord.xy/px;at.y=1080.-at.y;vec4 v=look(over_,at);vec3 c=navy(at)*(1.-v.a)+v.rgb;
      if(ringon>0.){float d=distance(at,vec2(clamp(at.x,string.x,string.y),string.z)),k=exp(-pow((d-ring)/wide,2.))*ringon;if(k>.003)c=mix(c,hex(0x5F8CF0),look(map_,at).a*k);}
      o=vec4(c,1);}`);

  // ------------------------------------------------------------------------------------------------ cloth: it comes rolled up, falls open, then gravity and wind move it
  const FALL = 4300, CORE = 5, LAYER = 2.6;                  // how fast it falls; the core of the roll and the thickness of its layers
  const WIND = {lunar: [1, 0], solar: [.85, 2.1], greg: [.85, 4.4]};
  function hang(kind) {
    const {box: [x, , w], edge} = D.ribbons[kind], main = kind === 'lunar', top = main ? M.y+14 : D.ribbons[kind].box[1], [force, seed] = WIND[kind];
    const nu = 17, nv = 41, n = nu*nv, rest = new Float64Array(3*n), P = new Float64Array(3*n), Q = new Float64Array(3*n), V = new Float64Array(3*n), N = new Float64Array(3*n);
    const long = Math.max(...edge)-top, start = T.fall+(main ? 0 : kind === 'solar' ? .09 : .16), open = start+Math.sqrt(2*long/FALL);
    const frames = Math.ceil((D.seconds-open)*60)+2, film = new Float32Array(frames*3*n);
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
      const k = 3*(j*nu+i), down = (edge[i*80/(nu-1)]-top)*j/(nv-1);
      rest[k] = x+w*i/(nu-1); rest[k+1] = top+down;
      V[k+2] = -(main ? 620 : 520)*(down/long)**3; }                                     // the end of the roll whips through
    P.set(rest);
    const pairs = [];
    const tie = (i, j, a, b, slack) => { if (j+b && i+a >= 0 && i+a < nu && j+b < nv) { const p = 3*(j*nu+i), q = 3*((j+b)*nu+i+a); pairs.push([p, q, Math.hypot(rest[p]-rest[q], rest[p+1]-rest[q+1]), slack, j ? 1 : 0, 1]); } };
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { tie(i, j, 0, 1, 0); tie(i, j, 1, 0, 0); tie(i, j, 1, 1, 2e-6); tie(i, j, -1, 1, 2e-6); tie(i, j, 0, 2, 2.2e-5); tie(i, j, 2, 0, 1.2e-5); }
    const steps = 10, dt = 1/60/steps, stiff = pairs.map(q => q[3]/dt/dt);
    for (let f = 0; f < frames; f++) {
      film.set(P, f*3*n);
      const now = f/60, iron = .1+.35*smooth(now, .6, 1.6), gust = force*(1-.45*smooth(now, .5, 2));
      for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {                        // which way every point of the cloth faces
        const k = 3*(j*nu+i), l = i ? k-3 : k, r = i < nu-1 ? k+3 : k, a = j ? k-3*nu : k, b = j < nv-1 ? k+3*nu : k;
        const ux = P[r]-P[l], uy = P[r+1]-P[l+1], uz = P[r+2]-P[l+2], vx = P[b]-P[a], vy = P[b+1]-P[a+1], vz = P[b+2]-P[a+2];
        const cx = uy*vz-uz*vy, cy = uz*vx-ux*vz, cz = ux*vy-uy*vx, c = 1/(Math.hypot(cx, cy, cz)+1e-9);
        N[k] = cx*c; N[k+1] = cy*c; N[k+2] = cz*c; }
      for (let s = 0; s < steps; s++) {
        const time = now+s*dt, slow = 1-(.8+1.4*iron)*dt;
        for (let j = 1; j < nv; j++) for (let i = 0; i < nu; i++) {
          const k = 3*(j*nu+i), a = (rest[k]-x)/w, b = (rest[k+1]-top)/long;
          const wx = 60*gust*wave(time*1.9+b, seed), wz = 330*gust*(wave(time*2.6-b*4.2+a*1.7, seed+1)+.1);
          const push = 7*((wx-V[k])*N[k]-V[k+1]*N[k+1]+(wz-V[k+2])*N[k+2]);
          V[k] += (push*N[k]-iron*60*(P[k]-rest[k]))*dt; V[k+1] += (4300+push*N[k+1])*dt; V[k+2] += (push*N[k+2]-iron*30*P[k+2])*dt;
          for (let c = 0; c < 3; c++) { V[k+c] *= slow; Q[k+c] = P[k+c]; P[k+c] += V[k+c]*dt; } }
        for (let c = 0; c < pairs.length; c++) {
          const [p, q, length, , wp, wq] = pairs[c], X = P[p]-P[q], Y = P[p+1]-P[q+1], Z = P[p+2]-P[q+2], now = Math.sqrt(X*X+Y*Y+Z*Z)+1e-9, m = (now-length)/(wp+wq+stiff[c])/now;
          P[p] -= wp*m*X; P[p+1] -= wp*m*Y; P[p+2] -= wp*m*Z; P[q] += wq*m*X; P[q+1] += wq*m*Y; P[q+2] += wq*m*Z; }
        for (let k = 3*nu; k < 3*n; k++) V[k] = (P[k]-Q[k])/dt; } }
    return {kind, nu, nv, rest, film, frames, start, open, top, long, x, w, main}; }
  const cloths = Object.fromEntries(Object.keys(D.ribbons).map(k => [k, hang(k)]));
  const fallen = (c, t) => t <= c.start ? 0 : .5*FALL*(t-c.start)**2;                    // how much of a cloth is already open

  function roll(c, t) {                                      // where a point of the cloth is while the roll comes down: rest height on the card -> [height, distance to the front]
    if (t >= c.open) return null;
    const free = fallen(c, t)*K, layer = LAYER*K, R = Math.sqrt((CORE*K)**2+(c.long*K-free)*layer/Math.PI), top = gy(c.top), down = dip(t);
    return y => {
      const a = y-top-free;
      if (a <= 0) return [y+down, 0];
      const turn = (R-Math.sqrt(Math.max(R*R-layer*a/Math.PI, 1)))*2*Math.PI/layer, r = R-layer*turn/2/Math.PI;
      return [top+free+r*Math.sin(turn)+down, R-r*Math.cos(turn)]; }; }

  function shape(c, t) {                                     // the net at one moment
    const f = clamp((t-c.open)*60, 0, c.frames-2), i = Math.floor(f), k = f-i, m = 3*c.nu*c.nv, a = i*m, b = a+m, o = new Float64Array(m), left = 1-smooth(t, ...T.calm);
    for (let n = 0; n < m; n++) o[n] = c.rest[n]+(c.film[a+n]+(c.film[b+n]-c.film[a+n])*k-c.rest[n])*left;
    return o; }

  // the net is drawn three times finer, bent smoothly between its points
  const FINE = 3, bend = s => [((-.5*s+1)*s-.5)*s, (1.5*s-2.5)*s*s+1, ((-1.5*s+2)*s+.5)*s, (.5*s-.5)*s*s];
  function net(nu, nv) {
    const beyond = [.9, 2.3], mu = (nu-1)*FINE+3, mv = (nv-1)*FINE+2, us = [-beyond[0]], vs = [];
    for (let i = 0; i <= (nu-1)*FINE; i++) us.push(i/FINE);
    us.push(nu-1+beyond[0]);
    for (let j = 0; j <= (nv-1)*FINE; j++) vs.push(j/FINE);
    vs.push(nv-1+beyond[1]);
    const I = [];
    for (let j = 0; j < mv-1; j++) for (let i = 0; i < mu-1; i++) { const a = j*mu+i; I.push(a, a+1, a+mu, a+1, a+mu+1, a+mu); }
    const vao = gl.createVertexArray(), buffer = gl.createBuffer();
    gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, buffer); gl.bufferData(gl.ARRAY_BUFFER, mu*mv*28, gl.DYNAMIC_DRAW);
    for (const [i, size, from] of [[0, 3, 0], [1, 2, 12], [2, 2, 20]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, size, gl.FLOAT, false, 28, from); }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(I), gl.STATIC_DRAW);
    return {mu, mv, us, vs, vao, buffer, count: I.length, data: new Float32Array(mu*mv*7), xyz: new Float64Array(mu*mv*5)}; }
  const between = (list, n) => list.map(v => {               // the four neighbours of a place and their weights
    if (v < 0) return [[0, 0, 1, 0], [0, 1-v, v, 0]];
    if (v > n-1) return [[0, n-1, n-2, 0], [0, 1+v-n+1, n-1-v, 0]];
    const i = Math.min(Math.floor(v), n-2);
    return [[i ? i-1 : 0, i, i+1, Math.min(i+2, n-1)], bend(v-i)]; });
  const LIGHT = (v => v.map(q => q/Math.hypot(...v)))([-.42, -.62, .8]);
  function lay(m, nu, nv, P, R, rolled) {                    // P: points of the net on the card, R: where they are at rest
    m.pu ||= between(m.us, nu); m.pv ||= between(m.vs, nv);
    const {mu, mv, xyz, data} = m;
    for (let j = 0, o = 0; j < mv; j++) for (let i = 0; i < mu; i++, o += 5) {
      const [iu, wu] = m.pu[i], [iv, wv] = m.pv[j];
      let a = 0, b = 0, c = 0, d = 0, e = 0;
      for (let q = 0; q < 4; q++) { const w1 = wv[q]; if (w1) for (let p = 0; p < 4; p++) { const w = w1*wu[p]; if (w) { const k = 3*(iv[q]*nu+iu[p]); a += w*P[k]; b += w*P[k+1]; c += w*P[k+2]; d += w*R[k]; e += w*R[k+1]; } } }
      if (rolled) [a, b, c] = [d, ...rolled(e)];
      xyz[o] = a; xyz[o+1] = b; xyz[o+2] = c; xyz[o+3] = d; xyz[o+4] = e; }
    for (let j = 0, o = 0; j < mv; j++) for (let i = 0; i < mu; i++, o++) {
      const l = 5*(i ? o-1 : o), r = 5*(i < mu-1 ? o+1 : o), a = 5*(j ? o-mu : o), b = 5*(j < mv-1 ? o+mu : o), k = 5*o, g = 7*o;
      const ux = xyz[r]-xyz[l], uy = xyz[r+1]-xyz[l+1], uz = xyz[r+2]-xyz[l+2], vx = xyz[b]-xyz[a], vy = xyz[b+1]-xyz[a+1], vz = xyz[b+2]-xyz[a+2];
      let nx = uy*vz-uz*vy, ny = uz*vx-ux*vz, nz = ux*vy-uy*vx;
      const c = 1/(Math.hypot(nx, ny, nz)+1e-9), side = nz < 0 ? -1 : 1;
      data[g] = xyz[k]; data[g+1] = xyz[k+1]; data[g+2] = xyz[k+2]; data[g+3] = xyz[k+3]; data[g+4] = xyz[k+4];
      data[g+5] = side*c*(nx*LIGHT[0]+ny*LIGHT[1]+nz*LIGHT[2])/LIGHT[2]-1; data[g+6] = nz*c; }
    gl.bindBuffer(gl.ARRAY_BUFFER, m.buffer); gl.bufferSubData(gl.ARRAY_BUFFER, 0, data); }
  const cloth = program(`in vec3 at;in vec2 home,glow;uniform vec4 view,box,aside;uniform vec2 eye;out vec2 uv,rest,lg;
    void main(){vec2 p=eye+(at.xy-eye)*(1.+at.z/2400.)+aside.xy+aside.zw*at.z,n=(p-view.xy)/view.zw*2.-1.;gl_Position=vec4(n.x,-n.y,-at.z/900.,1);
      uv=vec2((home.x-box.x)/box.z,1.-(home.y-box.y)/box.w);rest=home;lg=glow;}`,
    `in vec2 uv,rest,lg;out vec4 o;uniform sampler2D tex;uniform vec4 open_;uniform vec3 shade,shine,lining;uniform float mode,alpha;
    void main(){vec4 c=texture(tex,uv);if(open_.z>0.)c*=smoothstep(-.5,.5,(open_.y-abs(rest.x-open_.x))/open_.z);
      if(mode>.5){o=vec4(c.a*smoothstep(-.5,.5,rest.y-open_.w));return;}
      if(c.a<.004)discard;
      bool back=lg.y<0.;if(back)c.rgb=lining*c.a;
      float s=back?clamp(lg.x*.42,-.36,.2):clamp(lg.x,-.8,.42);c.rgb=s<0.?c.rgb*(1.+s*shade):mix(c.rgb,shine*c.a,s*1.15);
      o=c*alpha;}`, ['at', 'home', 'glow']);

  const painted = {}, meshes = {}, atRest = {};
  for (const [kind, c] of Object.entries(cloths)) {
    const [x, y, w, h] = D.pieces[kind === 'lunar' ? 'cloth' : 'side:'+kind];
    painted[kind] = {...target(Math.round(w*PX), Math.round(h*PX), 'rgba8'), box: [x, y, w, h]};
    meshes[kind] = net(c.nu, c.nv);
    atRest[kind] = c.rest.map((v, i) => i%3 === 0 ? gx(v) : i%3 === 1 ? gy(v) : 0); }
  const trace = target(...[2, 3].map(q => Math.round((Math.max(...Object.keys(D.ribbons).map(k => D.pieces[`${k}:${D.ribbons[k].today}`][q]))+40)*PX)), 'half');   // for quick numbers
  const cloud = [0, 1].map(() => target(S/4, S/4, 'rgba8'));
  const blur = program(FULL, `in vec2 uv;out vec4 o;uniform sampler2D tex;uniform vec2 way;uniform float sigma;
    void main(){float a=texture(tex,uv).a,s=1.;for(float i=1.;i<=ceil(sigma*3.);i+=1.){float w=exp(-.5*i*i/sigma/sigma);a+=w*(texture(tex,uv+way*i).a+texture(tex,uv-way*i).a);s+=2.*w;}o=vec4(a/s);}`);
  const dim = program(FULL, 'in vec2 uv;out vec4 o;uniform sampler2D tex;uniform vec4 color;void main(){o=vec4(color.rgb,1)*color.a*texture(tex,uv).a;}');

  // ------------------------------------------------------------------------------------------------ counting the days
  const days = {};
  for (const kind of Object.keys(D.ribbons)) {
    const n = D.ribbons[kind].today, [a, b] = T.count[kind], start = b-(b-a)*Math.min(1, .45+n/20);
    days[kind] = {n, start, end: b,
      share: t => out(part(t, start, b), 2.1),                                           // fast at first, the last days can be read
      when: i => start+(b-start)*(1-(1-clamp((i-.5)/n))**(1/2.1))}; }                    // the moment day i arrives
  const wheel = (kind, t) => {                               // which day is seen: 12.5 = half way from the 12th to the 13th
    const {n, when} = days[kind];
    let i = 0;
    while (i < n && t >= when(i+1)+.09) i++;
    if (t > when(n)+1.2) return n;
    if (t > when(n)-.09) return n-1+settle(t-when(n)+.09, 2.4, 11);                      // the last one clicks into its place
    const at = when(i+1), gap = Math.min(at-(i ? when(i) : at-1), i+1 < n ? when(i+2)-at : 1, .18);
    return i+soft(part(t, at-gap/2, at+gap/2)); };

  // the Moon: its bright side grows from the new Moon to the phase of that night
  const face = program(`uniform vec4 view;uniform vec3 disc;out vec2 at;
    void main(){vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;at=disc.xy+c*(disc.z+2.);vec2 n=(at-view.xy)/view.zw*2.-1.;gl_Position=vec4(n.x,-n.y,0,1);}`,
    `in vec2 at;out vec4 o;uniform sampler2D tex;uniform vec2 dark,lit,sheetsize;uniform vec3 disc;uniform float zoom,side,k,px;
    void main(){vec2 p=(at-disc.xy)/disc.z,q=(at-disc.xy)/zoom+disc.xy;float rim=smoothstep(.5,-.5,(length(p)-1.)*disc.z*px);
      float e=k*sqrt(max(1.-p.y*p.y,0.)),day=smoothstep(-.5,.5,(side*p.x-e)*disc.z*px);
      o=mix(texture(tex,(q+dark)/sheetsize),texture(tex,(q+lit)/sheetsize),day)*rim;}`);
  const offset = name => { const [x, y, , , u, v] = D.pieces[name]; return [u-x, v-y]; };

  function paintCloth(kind, t) {                             // what is printed on a cloth: the days roll through like the date wheel of a watch
    const o = painted[kind], view = o.box, main = kind === 'lunar', day = days[kind];
    onto(o, [0, 0, 0, 0]); gl.disable(gl.DEPTH_TEST); over();
    piece(main ? 'cloth' : 'side:'+kind, {view});
    const k = main ? 1 : out(part(t, day.start-.35, day.start+.15), 4);
    piece('label:'+kind, {view, alpha: k, move: [0, 16*(1-k)]});
    const seen = at => {                                     // the two numbers that share the front of the wheel at this moment
      const i = Math.floor(at), list = [];
      for (const n of [i, i+1]) if (n >= 1 && n <= day.n && Math.abs(n-at) < 1) list.push([n, (n-at)*1.35]);
      return list; };
    const paintDay = (n, turn, view, alpha) => { const [, , , h] = D.pieces[`${kind}:${n}`], front = Math.cos(turn); piece(`${kind}:${n}`, {view, alpha: alpha*clamp((front-.27)/.73)**1.5, move: [0, .4*h*Math.sin(turn)], zoom: [1, front]}); };
    const now = wheel(kind, t), before = wheel(kind, t-SHUTTER), after = wheel(kind, t+SHUTTER);
    if (before === after) { if (now) paintDay(now, 0, view, 1); }
    else {
      const box = D.pieces[`${kind}:${day.n}`].slice(0, 4), many = 8;
      onto(trace, [0, 0, 0, 0]); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
      const place = [box[0]-20, box[1]-20, trace.w/PX, trace.h/PX];
      for (let q = 0; q < many; q++) for (const [n, turn] of seen(wheel(kind, t+((q+.5)/many-.5)*1.4*SHUTTER))) paintDay(n, turn, place, 1/many);
      onto(o); over(); stamp({box: place, src: [0, 1, 1, -1], view, tex: trace.tex}); }
    for (const [name, from] of [['month:', day.end-.6], ['year:', day.end-.45]]) {
      const k = out(part(t, from, from+.55), 4), b = D.pieces[name+kind];
      if (k > 0) piece(name+kind, {view, move: [0, (1-k)*b[3]*.8], win: k < 1 ? [b[1]-60, b[1]+b[3]-1, 1, 12] : WHOLE.win, alpha: smooth(k, 0, .4)}); }
    const pop = main ? settle(t-day.start+.12, 1.5, 7) : 0;
    if (pop > 0) {
      const [bx, by, br, phase] = D.moon, k = day.share(t), at = [gx(bx), gy(by)], now = phase > 180 ? mix(0, Math.min(phase, 320), k) : mix(0, Math.max(phase, 40), k);
      piece('moon', {view, zoom: [pop, pop], pivot: at});
      gl.bindVertexArray(empty);
      use(face, {view, disc: [...at, br*K*.76*pop], dark: offset('moon_dark'), lit: offset('moon_lit'), zoom: pop, sheetsize: D.sheet, tex: sheet, side: now < 180 ? 1 : -1, k: Math.cos(now*Math.PI/180), px: PX});
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } }

  // ------------------------------------------------------------------------------------------------ the pieces in motion
  const taut = cloths.lunar.open;                            // the moment the falling cloth pulls at the line
  const dip = t => 5*swing(t-taut, 2.3, 6.5);                // the weekday gives way a little under the cloth and springs back
  const opened = t => out(part(t, ...T.hem), 3.2)*(gx(M.b)-gx(M.a)+30)/2;

  function edgeShift(c, t) {                                 // how far the lower edge of a cloth is from its place at rest
    const f = clamp((t-c.open)*60, 0, c.frames-2), i = Math.floor(f), k = f-i, m = 3*c.nu*c.nv, from = m-3*c.nu, o = new Float64Array(3*c.nu), left = 1-smooth(t, ...T.calm);
    for (let n = 0; n < o.length; n++) { const a = c.film[i*m+from+n]; o[n] = (a+(c.film[(i+1)*m+from+n]-a)*k-c.rest[from+n])*left; }
    return o; }
  const tone = (kind, i) => rgba(D.ribbons[kind].tones[i]);
  function fringe(kind, t) {                                 // the threads: every day that is counted lights up its thread, today's grows longer
    const c = cloths[kind], {threads, today} = D.ribbons[kind], day = days[kind], [past, rest, now] = [0, 1, 2].map(i => tone(kind, i)), parts = 5, thick = 4.4;
    const shifts = Array.from({length: parts+1}, (_, i) => edgeShift(c, t-.075*i/parts)), step = c.w/(c.nu-1), fade = c.main ? 1 : smooth(t, c.start, c.start+.25);
    threads.forEach(([x, a, b], i) => {
      const loose = t-c.start-Math.sqrt(2*Math.max(a-c.top, 0)/FALL);                      // its place has come out of the roll
      if (loose <= 0) return;
      const since = t-day.when(i+1), lit = i < today ? smooth(since, 0, .12) : 0, last = i === today-1, spark = i < today && since > 0 ? Math.exp(-7*since) : 0;
      const color = rest.map((v, n) => mix(mix(v, (last ? now : past)[n], lit), 1, spark*.55)), long = settle(loose, 2.2, 8)*17+(last ? 12*settle(since, 2.4, 6.5) : 7*spark*Math.sin(Math.min(since*22, Math.PI))*(i < today ? 1 : 0));
      color[3] *= fade;
      const u = clamp((x-c.x)/step, 0, c.nu-1.001), n = Math.floor(u), w = u-n;
      let before = null;
      for (let s = 0; s <= parts; s++) {
        const [dx, dy, dz] = [0, 1, 2].map(q => mix(shifts[s][3*n+q], shifts[s][3*n+3+q], w)), near = 1+dz*K/2400;
        const put = (px, py) => [540+(gx(px+dx)-540)*near, 430+(gy(py+dy)+dip(t)-430)*near], row = [put(x, a+long*s/parts), put(x+thick, mix(b, a+long, s/parts))];
        if (before) quad(before[0], before[1], row[1], row[0], color);
        before = row; } }); }

  const flap = D.pieces.flap.slice(0, 4), HOIST = [560.4, -23.1], flagNet = net(9, 9), flagPaint = {...target(Math.round(flap[2]*PX), Math.round(flap[3]*PX), 'rgba8'), box: flap};
  onto(flagPaint, [0, 0, 0, 0]); over(); piece('flap', {view: flap});
  const flagRest = Float64Array.from({length: 243}, (_, i) => { const n = Math.floor(i/3); return [flap[0]+flap[2]*(n%9)/8, flap[1]+flap[3]*Math.floor(n/9)/8, 0][i%3]; });
  function flag(t, cam) {                                    // the banner of the logo: first it flies on Noshaq, then it takes its place in the logo
    const go = inOut(part(t, ...T.logo), 2.6), open = settle(t-T.flag-.12, .95, 4.6), size = mix(mix(.86, .74, smooth(t, 0, T.logo[0])), 1, go);
    if (t < T.flag-.2) return;
    const [sx, sy] = cam.see(land.top[0], land.top[1], land.top[2]+20), up = 178*size*out(part(t, T.flag-.2, T.flag+.2)), pole = [sx, sy-up];
    const at = [mix(pole[0], HOIST[0], go), mix(pole[1], HOIST[1], go)-70*Math.sin(Math.PI*go)*(1-go)], wind = 1-smooth(t, T.logo[1]-.35, T.logo[1]+.9);
    const down = up*(1-smooth(go, .02, .4));
    if (down > 1) { const w = 1.5, c = [.86, .91, 1, 1]; quad([at[0]-w*.7, at[1]-3], [at[0]+w*.7, at[1]-3], [at[0]+w, at[1]+down], [at[0]-w, at[1]+down], c); paintShapes(); }
    if (open <= 0) return;
    const P = new Float64Array(243);
    for (let i = 0; i < 81; i++) {
      const x = HOIST[0]-flagRest[3*i], y = flagRest[3*i+1]-HOIST[1], d = x/145, turn = 2*Math.PI*(d*.95-1.45*t), loose = wind*(7+15*Math.exp(-3*Math.max(t-T.flag, 0)));
      P[3*i] = at[0]-size*x*mix(.03, 1-.05*wind*(.5+.5*Math.sin(turn+1)), open);
      P[3*i+1] = at[1]+size*(y+loose*d*Math.sin(turn)+(1-Math.min(open, 1))*d*50);
      P[3*i+2] = size*loose*2.1*d*Math.cos(turn+y*.012); }
    lay(flagNet, 9, 9, P, flagRest);
    gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.clear(gl.DEPTH_BUFFER_BIT); gl.depthFunc(gl.LEQUAL);
    gl.bindVertexArray(flagNet.vao);
    use(cloth, {...PLAIN, eye: at, box: flap, tex: flagPaint.tex});
    gl.drawElements(gl.TRIANGLES, flagNet.count, gl.UNSIGNED_INT, 0); gl.disable(gl.DEPTH_TEST); }
  // shadows on amber turn to deep orange, light turns to pale gold; on blue both stay blue
  const PLAIN = {view: CARD, aside: [0, 0, 0, 0], eye: [540, 430], open_: [0, 0, 0, 0], shade: [.55, .85, 1.1], shine: [1, .87, .56], lining: rgb('#FF9A0A'), mode: 0, alpha: 1};

  const route = L.route, HALF = M.thick*K/2, LINE = gy(M.y)-HALF;
  const ends = D.rtl ? [D.parts.half[1][0]+D.parts.half[1][2], D.parts.half[0][0]] : [gx(M.x0), gx(M.x1)];
  const READY = T.name+1.3;                                  // the weekday stands: from here on it is one piece
  function line(t, cam) {                                    // the contour line is pulled tight until it is the stroke of the weekday
    const seen = smooth(t, T.line[0]-.5, T.line[0]-.2);
    if (!seen) return;
    if (t > READY) { if (!D.rtl) piece('line', {move: [0, dip(t)]}); return; }         // Pashto and Persian: the stroke is part of the weekday
    const n = route.length, k = inOut(part(t, ...T.line), 2.1), half = mix(1.5, HALF, soft(part(k, .55, 1))), hum = t-T.tight, slant = D.rtl ? 0 : HALF*.42*part(k, .8, 1);
    const p = route.map(([x, y], i) => {
      const s = i/(n-1), [a, b] = t < T.rise[1]+.05 ? cam.see(...place(x, y), L.level) : [x, y], pull = clamp(k*1.08-.16*Math.sin(Math.PI*s)*(1-k));
      return [mix(a, mix(ends[0]+(D.rtl ? 0 : slant), ends[1]-(D.rtl ? 0 : slant), s), pull), mix(b, LINE, pull)+9*Math.sin(Math.PI*s*3)*swing(hum, 6.5, 7)+dip(t)]; });
    let before = null;
    for (let i = 0; i < n; i++) {
      const a = p[Math.max(i-1, 0)], b = p[Math.min(i+1, n-1)], dx = b[0]-a[0], dy = b[1]-a[1], l = Math.hypot(dx, dy)+1e-6, q = [-dy/l*half-slant, dx/l*half];
      const row = [[p[i][0]-q[0], p[i][1]-q[1]], [p[i][0]+q[0], p[i][1]+q[1]]];
      if (before) quad(before[0], row[0], row[1], before[1], [1, 1, 1, seen]);
      before = row; }
    paintShapes(); }

  function name(t) {                                         // the weekday grows out of the line
    const [x, y, w, h] = D.pieces.name, move = [0, dip(t)];
    if (t < T.name) return;
    if (t > READY) return piece('name', {move});
    if (D.rtl) for (const [n, [a, , b]] of D.parts.half.entries()) {
      const inner = n ? a+b : a, rect = n ? [x, y, inner-x, h] : [inner, y, x+w-inner, h], k = out(part(t, T.name+.05*n, T.name+.6+.05*n), 2.6), tall = settle(t-T.name-.05*n, 1.35, 7.5);
      piece('name', {move, piece: rect, zoom: [1, mix(.1, 1, tall)], pivot: [inner, LINE], ink: [inner, LINE, 1, .9], far: [k*(b+h*.8+30), 26]}); }
    else D.parts.letter.forEach(([a, , b], i) => {
      const k = settle(t-T.name-.026*i, 1.2, 9);
      piece('name', {piece: [a, y, b, h], move: [0, (1-k)*h*.62+move[1]], win: k < .999 || t < T.name+1 ? [y-60, gy(M.top)+dip(t)+2, 1, .8] : WHOLE.win}); }); }

  function logo(t) {
    const k = inOut(part(t, T.logo[0]+.35, T.logo[1]+.35), 2);
    if (k <= 0) return;
    const at = mix(700, 400, k), way = [.857, -.515];          // the letters appear in reading order, along the slope of the banner
    const cut = k < 1 ? [...way, way[0]*at-way[1]*(-76), 26] : WHOLE.cut;
    piece('letters', {cut, move: [14*(1-k), 0]}); piece('he', {cut, move: [14*(1-k), 0]}); }

  function foot(t) {
    const {bar, handle, chip} = D.parts, [x, y, , h] = D.pieces.foot, [bx, by, bw, bh] = bar[0], from = T.foot;
    const k0 = settle(t-from, 1.3, 8), k1 = out(part(t, from+.12, from+.8), 4), left = bx-3, right = handle[0][0]+handle[0][2]+5;
    if (t < from) return;
    if (t > from+2) return piece('foot');
    piece('foot', {piece: [bx-2, by-2, bw+4, bh+4], zoom: [1, k0], alpha: part(k0, 0, .3)});
    piece('foot', {piece: [x, y, left-x, h], move: [(1-k1)*(left-x)*.55, 0], hold: [-1, 0, -(bx+bw/2-3), 10], alpha: smooth(k1, 0, .5)});
    piece('foot', {piece: [bx+bw+2, y, right-bx-bw-2, h], move: [-(1-k1)*(right-bx-bw)*.7, 0], hold: [1, 0, bx+bw/2+3, 10], alpha: smooth(k1, 0, .5)});
    chip.slice(1).forEach(([a, b, c, d], i) => { const k = settle(t-from-.3-.07*i, 1.25, 7.5); piece('foot', {piece: [a-2, b-2, c+4, d+4], zoom: [k, k], alpha: part(k, 0, .4)}); }); }

  function strip(t) {                                        // the week: the light runs from Saturday to today
    const [a, b] = T.strip, wide = 1080/7, up = out(part(t, a-.5, a-.05)), on = out(part(t, a-.1, a+.12)), day = mix(0, D.week, inOut(part(t, a, a+(b-a)*Math.sqrt(D.week/6)), 2.4)), x = (D.rtl ? 6-day : day)*wide;
    if (!up) return;
    piece('strip', {move: [0, 10*(1-up)]});
    if (on) piece('strip_on', {piece: [x, 1070, wide, 10], move: [0, 10*(1-on)]}); }

  // ------------------------------------------------------------------------------------------------ one picture
  const stage = {...target(S, S, 'rgb10', 4), whole: true}, sum = {...target(S, S, 'half'), whole: true};
  const copy = program(FULL, 'in vec2 uv;out vec4 o;uniform sampler2D tex;uniform float alpha;void main(){o=vec4(texture(tex,uv).rgb*alpha,alpha);}');
  const add = program(FULL, 'in vec2 uv;out vec4 o;uniform sampler2D tex;uniform float share;void main(){o=vec4(pow(texture(tex,uv).rgb,vec3(2.2))*share,share);}');

  function scene(t, still, on) {                             // still = the time at which the mountains were painted; on = they are already there, the rest is painted over them
    const cam = t < T.rise[1]+.5 ? camera(still) : null, hung = t > T.hem[0], down = dip(t), wide = opened(t);
    if (hung) {
      for (const [kind, c] of Object.entries(cloths)) {
        paintCloth(kind, t);
        const P = shape(c, t);
        for (let k = 0; k < P.length; k += 3) { P[k] = gx(P[k]); P[k+1] = gy(P[k+1])+down; P[k+2] *= K; }
        lay(meshes[kind], c.nu, c.nv, P, atRest[kind], roll(c, t)); }
      onto(cloud[0], [0, 0, 0, 0]); gl.disable(gl.BLEND);     // the shadow of the main cloth falls further when the cloth swings forward
      gl.bindVertexArray(meshes.lunar.vao);
      use(cloth, {...PLAIN, aside: [0, 12*K, .1, .28], open_: [540, wide, 2, gy(M.y)], mode: 1, box: painted.lunar.box, tex: painted.lunar.tex});
      gl.drawElements(gl.TRIANGLES, meshes.lunar.count, gl.UNSIGNED_INT, 0);
      for (const [a, b, way] of [[0, 1, [4/S, 0]], [1, 0, [0, 4/S]]]) { onto(cloud[b]); screen(blur, {tex: cloud[a].tex, way, sigma: 14*K*PX/4}); } }

    if (on) onto(on); else onto(stage, [0, 0, 0, 1]);
    gl.disable(gl.BLEND);
    const map = smooth(t, T.rise[1]-.1, T.rise[1]+.35), sound = t-T.tight;
    if (map > 0) screen(ground, {tex: sheet, over_: [...offset('over'), 0, 0], map_: [...offset('map'), 0, 0], sheetsize: D.sheet, px: PX, string: [ends[0], ends[1], LINE, 0], ring: sound*520, wide: 62, ringon: sound > 0 ? .85*Math.exp(-1.5*sound)*smooth(sound, 0, .1) : 0});
    over();
    if (map < 1 && !on) screen(copy, {tex: landscape.tex, alpha: 1-map});
    const net = (kind, more) => {
      gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.depthFunc(gl.LEQUAL); gl.clear(gl.DEPTH_BUFFER_BIT); gl.bindVertexArray(meshes[kind].vao);
      use(cloth, {...PLAIN, box: painted[kind].box, tex: painted[kind].tex, ...more});
      gl.drawElements(gl.TRIANGLES, meshes[kind].count, gl.UNSIGNED_INT, 0); gl.disable(gl.DEPTH_TEST); };
    if (hung) for (const kind of ['solar', 'greg']) if (t > cloths[kind].start) {
      net(kind, {shade: [.8, .75, .55], shine: [.62, .74, 1], lining: rgb('#1D3F92'), alpha: smooth(t, cloths[kind].start, cloths[kind].start+.3)}); fringe(kind, t); paintShapes(); }
    if (!D.rtl) line(t, cam);
    if (hung) screen(dim, {tex: cloud[0].tex, color: [0, 10/255, 32/255, .5]});
    if (D.rtl) line(t, cam);
    name(t);
    if (hung) {
      const [x, y, w] = D.pieces.cloth, seam = gy(M.y+14);
      piece('cloth', {move: [0, down], piece: [x, y, w, seam-y+3], ink: [540, 0, 1, 0], far: wide < w/2 ? [wide, 1.5] : [0, 0]});
      net('lunar', {open_: [540, wide, wide < w/2 ? 1.5 : 0, 0]}); fringe('lunar', t); paintShapes();
      piece('shades', {move: [0, down], alpha: smooth(t, T.hem[1]-.12, T.hem[1]+.1)}); }
    if (t < T.logo[1]+1) flag(t, cam || camera(still)); else piece('flap');
    logo(t);
    strip(t); foot(t); }

  // quick movements leave a trace, as in a camera: [from, to, pictures laid over one another, the part of the card that moves]
  const FAST = [[T.flag-.2, T.flag+.7, 3, t => { const [x, y] = camera(t).see(...land.top); return [x-170, y-215, x+40, y+10]; }], [T.logo[0], T.line[0], 3, () => [300, 0, 780, 200]], [T.line[0], T.hem[0], 6, () => [60, 0, 1020, 560]],
    [T.hem[0], T.hem[1], 4, () => [380, 290, 700, 400]], [T.fall, cloths.greg.open+.06, 8, () => [90, 280, 990, 960]], [T.foot, T.foot+.95, 3, () => [300, 1000, 780, 1080]]];
  const SHUTTER = .55/(D.fps || 60), STEP = 2.2;             // how long the shutter is open; how far something may move between two of these pictures
  function flight(t) {                                       // how many pictures the camera needs while it moves
    if (t >= T.rise[1]-.1) return 1;
    const a = camera(t-SHUTTER/2), b = camera(t+SHUTTER/2), far = [];
    for (const {box} of land.tiles) {
      const at = [(box[0]+box[1])/2, (box[2]+box[3])/2, (box[4]+box[5])/2], [x, y, d] = a.see(...at), [u, v] = b.see(...at);
      if (d > 0 && x > 0 && x < 1080 && y > 0 && y < 1080) far.push(Math.hypot(u-x, v-y)); }
    const move = far.sort((p, q) => p-q)[Math.floor(far.length*.9)];
    return move < 1.5 ? 1 : clamp(Math.ceil(move/STEP), 4, 6); }
  let shown = stage.tex, linear = 0;
  function paint(t, many) {
    t = clamp(t, 0, D.seconds);
    const all = many === 1 ? 1 : flight(t), [, , some, where] = many === 1 ? [0, 0, 1] : FAST.find(([a, b]) => t >= a && t < b) || [0, 0, 1];
    const lay = (n, work) => {
      gl.disable(gl.SCISSOR_TEST);
      for (let i = 0; i < n; i++) {
        const from = work(Math.max(t+((i+.5)/n-.5)*SHUTTER, 0), i);
        onto(sum); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); screen(add, {tex: from.tex, share: 1/n}); }
      region = null; onto(null); shown = sum.tex; linear = 1; };
    region = null;
    if (all > 1) {                                           // everything moves. Each picture is shifted by a part of a pixel: together they have smooth edges
      onto(sum, [0, 0, 0, 0]);
      const [x, y] = [.7549, .5698].map(k => { const v = Array.from({length: all}, (_, i) => i*k%1), mean = v.reduce((p, q) => p+q)/all; return v.map(q => (q-mean)/PX); });
      lay(all, (now, i) => { CARD[0] = x[i]; CARD[1] = y[i]; paintLand(now, quick, SHUTTER/all); scene(now, now, quick); return quick; });
      CARD[0] = CARD[1] = 0; return; }
    if (t < T.rise[1]+.4) paintLand(t, landscape, SHUTTER);
    scene(t, t); finish(stage); shown = stage.tex; linear = 0;
    if (some === 1) return;
    onto(sum); gl.disable(gl.BLEND); screen(add, {tex: stage.tex, share: 1});
    region = where(t).map(v => clamp(v, 0, 1080)); onto(sum, [0, 0, 0, 0]);
    lay(some, now => { scene(now, t); finish(stage); return stage; }); }

  // finer than 8 bits until the very end; a grain of less than one step then keeps the dark blue free of bands
  const GRAIN = `float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float grain(vec2 p){return hash(p)+hash(p+71.7)-1.;}
    uniform sampler2D tex;uniform float linear;vec3 look(vec2 uv){vec3 c=texture(tex,uv).rgb;return linear>.5?pow(max(c,0.),vec3(1./2.2)):c;}`;
  const show = program(FULL, `in vec2 uv;out vec4 o;${GRAIN}void main(){o=vec4(floor(look(uv)*255.+.5+.5*grain(gl_FragCoord.xy))/255.,1);}`);
  function draw(t, many) { paint(t, many); onto(null); gl.disable(gl.BLEND); screen(show, {tex: shown, linear}); }

  // the picture as video wants it: brightness of every point, colour of every fourth (BT.709, 8 bits, planes one after the other)
  const planes = program(FULL, `out vec4 o;uniform float size;${GRAIN}
    float luma(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
    vec3 at(vec2 p){return look((vec2(p.x,size-1.-p.y)+.5)/size);}
    float bright(vec2 p){return 16.+219.*luma(at(p))+.5*grain(p);}
    float tint(vec2 p,bool red){vec3 c=vec3(0);for(int y=0;y<2;y++){vec2 q=p*2.+vec2(0,y);c+=.5*at(q)+.25*(at(q-vec2(1,0)*step(.5,q.x))+at(q+vec2(1,0)));}c*=.5;
      float l=luma(c);return 128.+224.*(red?(c.r-l)/1.5748:(c.b-l)/1.8556)+.5*grain(p+(red?301.:501.));}
    void main(){vec2 f=floor(gl_FragCoord.xy);vec4 v;
      if(f.y<size)for(int i=0;i<4;i++)v[i]=bright(vec2(f.x*4.+float(i),f.y));
      else{float row=f.y-size,quarter=size/4.;bool red=row>=quarter;if(red)row-=quarter;
        for(int i=0;i<4;i++){float x=f.x*4.+float(i),h=size/2.;v[i]=tint(vec2(mod(x,h),row*2.+floor(x/h)),red);}}
      o=floor(clamp(v,0.,255.)+.5)/255.;}`);
  let sheetOfPlanes = null;
  function yuv(t, many) {
    paint(t, many);
    sheetOfPlanes ||= target(S/4, S*3/2, 'rgba8');
    onto(sheetOfPlanes); gl.disable(gl.BLEND); screen(planes, {tex: shown, linear, size: S});
    const o = new Uint8Array(S*S*3/2);
    gl.readPixels(0, 0, S/4, S*3/2, gl.RGBA, gl.UNSIGNED_BYTE, o);
    return o; }

  return {draw, yuv, seconds: D.seconds, taut}; }
