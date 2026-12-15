import {readLayer} from './glb.js';

const $ = id => document.getElementById(id);
const canvas = $('viewport');
const gl = canvas.getContext('webgl2', {antialias: true});
const status = $('load-status');
const camera = {position: [0, 0, 0], yaw: 0, pitch: 0};
const layers = new Map();
const objects = [null];
const held = new Set();
const axisLabels = ['X', 'Y', 'Z'];
let scene, selected = 0, pending = false, previous = 0, drag, pickTarget;
let firstFrame;
const fov = Math.tan(Math.PI / 6);
const started = performance.now();

function shader(type, source) {
  const compiled = gl.createShader(type);
  gl.shaderSource(compiled, source);
  gl.compileShader(compiled);
  if (!gl.getShaderParameter(compiled, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(compiled));
  return compiled;
}

function makeProgram() {
  const program = gl.createProgram();
  gl.attachShader(program, shader(gl.VERTEX_SHADER, `#version 300 es
    layout(location=0) in vec3 position;
    layout(location=1) in uint elementId;
    uniform vec3 camera, rightAxis, upAxis, forwardAxis;
    uniform vec2 projection;
    out vec3 point;
    flat out uint id;
    void main() {
      vec3 offset=position-camera;
      float depth=dot(offset,forwardAxis);
      gl_Position=vec4(dot(offset,rightAxis)*projection.x,dot(offset,upAxis)*projection.y,1.00020002*depth-.10001,depth);
      point=position;
      id=elementId;
    }`));
  gl.attachShader(program, shader(gl.FRAGMENT_SHADER, `#version 300 es
    precision highp float;
    precision highp int;
    in vec3 point;
    flat in uint id;
    uniform vec3 tint;
    uniform vec3 sectionAxis;
    uniform float cut, side;
    uniform bool sectionOn, picking;
    uniform uint selected;
    out vec4 color;
    void main() {
      if(sectionOn && side*(dot(point,sectionAxis)-cut)>0.) discard;
      if(picking) {
        color=vec4(vec3(uvec3(id & 255u,(id >> 8u) & 255u,(id >> 16u) & 255u))/255.,1.);
      } else {
        vec3 normal=cross(dFdx(point),dFdy(point));
        float light=.63+.37*abs(dot(normal/max(length(normal),.000001),normalize(vec3(.32,.86,.39))));
        color=vec4((id==selected?vec3(1.,.78,.23):tint)*light,1.);
      }
    }`));
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  return Object.fromEntries(['camera','rightAxis','upAxis','forwardAxis','projection','tint','sectionAxis','cut','side','sectionOn','picking','selected']
    .map(name => [name,gl.getUniformLocation(program,name)]));
}

function buffer(target, values) {
  gl.bindBuffer(target,gl.createBuffer());
  gl.bufferData(target,values,gl.STATIC_DRAW);
}

function upload(model) {
  const vao = gl.createVertexArray();
  gl.bindVertexArray(vao);
  buffer(gl.ARRAY_BUFFER,model.positions);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(0,3,gl.FLOAT,false,0,0);
  buffer(gl.ARRAY_BUFFER,model.ids);
  gl.enableVertexAttribArray(1);
  gl.vertexAttribIPointer(1,1,gl.UNSIGNED_INT,0,0);
  buffer(gl.ELEMENT_ARRAY_BUFFER,model.indices);
  gl.bindVertexArray(null);
  return {vao,count:model.indices.length,color:model.color};
}

let uniforms;
const horizontal = () => [Math.sin(camera.yaw),0,-Math.cos(camera.yaw)];
const right = () => [Math.cos(camera.yaw),0,Math.sin(camera.yaw)];
const forward = () => horizontal().map((value,i) => i === 1 ? Math.sin(camera.pitch) : value*Math.cos(camera.pitch));
const cross = ([a,b,c],[d,e,f]) => [b*f-c*e,c*d-a*f,a*e-b*d];
function move(vector, distance) { camera.position = camera.position.map((component,i) => component + vector[i]*distance); }

function resize() {
  const ratio = Math.min(window.devicePixelRatio || 1,1.5);
  const width = Math.max(1,Math.round(canvas.clientWidth*ratio));
  const height = Math.max(1,Math.round(canvas.clientHeight*ratio));
  if (canvas.width !== width || canvas.height !== height) { canvas.width=width; canvas.height=height; }
}

function draw(picking = false) {
  const direction = forward();
  const side = right();
  gl.viewport(0,0,canvas.width,canvas.height);
  gl.clearColor(...(picking ? [0,0,0,0] : [.07,.10,.15,1]));
  gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.uniform3fv(uniforms.camera,camera.position);
  gl.uniform3fv(uniforms.rightAxis,side);
  gl.uniform3fv(uniforms.upAxis,cross(side,direction));
  gl.uniform3fv(uniforms.forwardAxis,direction);
  gl.uniform2f(uniforms.projection,canvas.height/(canvas.width*fov),1/fov);
  gl.uniform1i(uniforms.picking,picking);
  gl.uniform1ui(uniforms.selected,selected);
  const axis = axisLabels.map((_,i) => Number(i===Number($('axis').value)));
  gl.uniform3fv(uniforms.sectionAxis,axis);
  gl.uniform1f(uniforms.cut,Number($('cut').value));
  gl.uniform1f(uniforms.side,$('reverse').checked ? -1 : 1);
  gl.uniform1i(uniforms.sectionOn,$('section').checked);
  for (const layer of layers.values()) {
    if (!layer.mesh || !layer.input.checked) continue;
    gl.bindVertexArray(layer.mesh.vao);
    gl.uniform3fv(uniforms.tint,layer.mesh.color);
    gl.drawElements(gl.TRIANGLES,layer.mesh.count,gl.UNSIGNED_INT,0);
  }
}

function frame(time) {
  pending = false;
  const dt = Math.min((time-previous)/1000,.05);
  previous = time;
  if (held.size) {
    const front = Number(held.has('KeyW'))-Number(held.has('KeyS'));
    const strafe = Number(held.has('KeyD'))-Number(held.has('KeyA'));
    const speed = 4/Math.max(1,Math.hypot(front,strafe));
    move(horizontal(),front*dt*speed);
    move(right(),strafe*dt*speed);
  }
  resize();
  draw();
  if (held.size) schedule();
}

function schedule() {
  if (pending) return;
  pending = true;
  requestAnimationFrame(frame);
}

function selection(id) {
  selected = id;
  const object = objects[id];
  $('selection').textContent = object ? `${object.layer} · ${object.name} (ID ${object.id})` : 'Click an element in the model.';
  $('clear').disabled = !object;
  sendSelectionToServer(object);
  schedule();
}

function sendSelectionToServer(object) {
  const data = object
    ? {type:'SELECT_ELEMENT', modelId:'BC-CAVE', elementId:String(object.id), name:object.name, layer:object.layer}
    : {type:'CLEAR_SELECTION', modelId:'BC-CAVE'};
  fetch('./selection', {
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body:JSON.stringify(data),
  }).catch(error => console.warn('Could not send selection to BC CAVE server:',error));
}

function sendLayerVisibilityToServer(spec, visible) {
  fetch('./selection', {
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body:JSON.stringify({
      type:'SET_LAYER_VISIBILITY', modelId:'BC-CAVE',
      layerId:spec.id, layer:spec.name, visible,
    }),
  }).catch(error => console.warn('Could not send layer visibility to BC CAVE server:',error));
}

function sendLayerVisibilitySnapshot() {
  const sectionCut = {
    enabled:$('section').checked,
    axis:Number($('axis').value),
    position:Number($('cut').value),
    reverse:$('reverse').checked,
  };
  fetch('./visibility', {
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body:JSON.stringify({
      type:'SYNC_LAYER_VISIBILITY', modelId:'BC-CAVE',
      layers:[...layers.values()].map(({spec,input}) => ({
        layerId:spec.id, layer:spec.name, visible:input.checked,
      })),
      sectionCut,
    }),
  }).catch(error => console.warn('Could not sync layer visibility with BC CAVE server:',error));
}

function sendSectionCutToServer() {
  fetch('./selection', {
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body:JSON.stringify({
      type:'SET_SECTION_CUT', modelId:'BC-CAVE',
      enabled:$('section').checked,
      axis:Number($('axis').value),
      position:Number($('cut').value),
      reverse:$('reverse').checked,
    }),
  }).catch(error => console.warn('Could not send section cut to BC CAVE server:',error));
}

function pickingFramebuffer() {
  if (pickTarget?.width===canvas.width && pickTarget.height===canvas.height) return pickTarget.framebuffer;
  if (pickTarget) {
    gl.deleteFramebuffer(pickTarget.framebuffer);
    gl.deleteTexture(pickTarget.texture);
    gl.deleteRenderbuffer(pickTarget.depth);
  }
  const framebuffer = gl.createFramebuffer();
  const texture = gl.createTexture();
  const depth = gl.createRenderbuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER,framebuffer);
  gl.bindTexture(gl.TEXTURE_2D,texture);
  gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA8,canvas.width,canvas.height);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,texture,0);
  gl.bindRenderbuffer(gl.RENDERBUFFER,depth);
  gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,canvas.width,canvas.height);
  gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,depth);
  if (gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE) throw new Error('Selection framebuffer is unavailable');
  pickTarget = {framebuffer,texture,depth,width:canvas.width,height:canvas.height};
  return framebuffer;
}

function pick(event) {
  resize();
  const rect = canvas.getBoundingClientRect();
  const x = Math.floor((event.clientX-rect.left)*canvas.width/rect.width);
  const y = canvas.height-1-Math.floor((event.clientY-rect.top)*canvas.height/rect.height);
  if (x<0 || y<0 || x>=canvas.width || y>=canvas.height) return;
  const pixel = new Uint8Array(4);
  try {
    gl.bindFramebuffer(gl.FRAMEBUFFER,pickingFramebuffer());
    gl.disable(gl.DITHER);
    draw(true);
    gl.readPixels(x,y,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
  } finally {
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    gl.enable(gl.DITHER);
  }
  selection(pixel[0]+256*pixel[1]+65536*pixel[2]);
}

function setView(name) {
  const view = scene.viewpoints[name];
  camera.position = [...view.position];
  const [x,y,z] = view.target.map((coordinate,i) => coordinate-camera.position[i]);
  camera.yaw = Math.atan2(x,-z);
  camera.pitch = Math.atan2(y,Math.hypot(x,z));
  schedule();
}

async function fetchChecked(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${url}: HTTP ${response.status}`);
  return response;
}

async function showLayer(layer) {
  if (layer.mesh) return;
  if (layer.loading) return layer.loading;
  layer.loading = (async () => {
    layer.label.title = 'Loading…';
    try {
      const response = await fetchChecked(new URL(layer.spec.url,layer.spec.manifestUrl || scene.url));
      const model = readLayer(await response.arrayBuffer(),(id,name) => objects.push({id,name,layer:layer.spec.name})-1);
      layer.mesh = upload(model);
      layer.label.title = '';
      if (firstFrame === undefined && layer.input.checked) {
        resize();
        draw();
        firstFrame = performance.now()-started;
        status.textContent = `Navigation ready in ${(firstFrame/1000).toFixed(2)} s · loading overview…`;
      }
      schedule();
    } catch (error) {
      layer.input.checked = false;
      layer.label.title = error.message;
      throw error;
    } finally { layer.loading = undefined; }
  })();
  return layer.loading;
}

function configureCut() {
  const i = Number($('axis').value);
  const min = Math.floor(Math.min(...scene.layers.map(layer=>layer.bounds[0][i]))*10)/10;
  const max = Math.ceil(Math.max(...scene.layers.map(layer=>layer.bounds[1][i]))*10)/10;
  const input = $('cut');
  Object.assign(input,{min,max,step:.1,value:(min+max)/2});
  updateCut();
}

function updateCut() {
  $('cut').disabled = !$('section').checked;
  $('cut-value').textContent = `${axisLabels[$('axis').value]} ${Number($('cut').value).toFixed(1)} m`;
  sendSectionCutToServer();
  schedule();
}

function controls() {
  $('overview').onclick = () => setView('overview');
  $('walk').onclick = () => { setView('walkthrough'); canvas.focus(); };
  $('clear').onclick = () => selection(0);
  $('axis').onchange = configureCut;
  $('section').onchange = $('reverse').onchange = $('cut').oninput = updateCut;
  canvas.addEventListener('contextmenu',event=>event.preventDefault());
  canvas.addEventListener('pointerdown',event => {
    canvas.focus();
    canvas.setPointerCapture(event.pointerId);
    drag = {x:event.clientX,y:event.clientY,distance:0,pan:event.button!==0||event.shiftKey};
  });
  canvas.addEventListener('pointermove',event => {
    if (!drag) return;
    const dx=event.clientX-drag.x,dy=event.clientY-drag.y;
    drag.distance+=Math.hypot(dx,dy);
    drag.x=event.clientX; drag.y=event.clientY;
    if (drag.pan) {
      move(right(),-dx*.035);
      move(cross(right(),forward()),dy*.035);
    } else if (drag.distance>3) {
      camera.yaw+=dx*.005;
      camera.pitch=Math.max(-1.5,Math.min(1.5,camera.pitch-dy*.005));
    }
    schedule();
  });
  canvas.addEventListener('pointerup',event => {
    const click=drag && !drag.pan && drag.distance<=3;
    drag=undefined;
    if (click) pick(event);
  });
  canvas.addEventListener('lostpointercapture',()=>{drag=undefined;});
  canvas.addEventListener('wheel',event => {event.preventDefault();move(forward(),-Math.sign(event.deltaY)*1.4);schedule();},{passive:false});
  canvas.addEventListener('keydown',event => {
    if (!['KeyW','KeyA','KeyS','KeyD'].includes(event.code)) return;
    event.preventDefault();
    held.add(event.code);
    schedule();
  });
  window.addEventListener('keyup',event=>held.delete(event.code));
  window.addEventListener('blur',()=>held.clear());
  canvas.addEventListener('blur',()=>held.clear());
  new ResizeObserver(schedule).observe(canvas);
}

async function boot() {
  if (!gl) throw new Error('WebGL 2 is unavailable. Open in a browser with hardware acceleration.');
  uniforms = makeProgram();
  gl.enable(gl.DEPTH_TEST);
  const response = await fetchChecked('./full_model/scene.json');
  scene = await response.json();
  scene.url = response.url;
  if (scene.schemaVersion!==1) throw new Error('Unsupported scene manifest');
  if (Array.isArray(scene.floors) && scene.floors.length) {
    const floorManifests = await Promise.all(scene.floors.map(async floor => {
      const floorResponse = await fetchChecked(new URL(floor.manifest,scene.url));
      const document = await floorResponse.json();
      return {document,url:floorResponse.url};
    }));
    scene.layers = floorManifests.flatMap(({document,url}) =>
      document.layers.map(layer => ({...layer,manifestUrl:url})));
    scene.viewpoints = scene.buildingViewpoints || scene.viewpoints;
    $('model-title').textContent = 'Full Building';
  }
  for (const spec of scene.layers) {
    const label=document.createElement('label');
    const input=document.createElement('input');
    input.type='checkbox'; input.checked=spec.initial;
    label.append(input,document.createTextNode(` ${spec.name}`));
    $('layers').append(label);
    const layer={spec,input,label};
    layers.set(spec.id,layer);
    input.onchange=()=>{
      if (!input.checked && objects[selected]?.layer===spec.name) selection(0);
      sendLayerVisibilityToServer(spec,input.checked);
      if (input.checked) showLayer(layer).catch(error=>{ status.textContent=error.message; });
      schedule();
    };
  }
  controls();
  configureCut();
  setView('overview');
  sendLayerVisibilitySnapshot();
  const initial=[...layers.values()].filter(layer=>layer.spec.initial).sort((a,b)=>a.spec.bytes-b.spec.bytes);
  const results=await Promise.allSettled(initial.map(showLayer));
  const failures=results.filter(item=>item.status==='rejected');
  if (failures.length) throw new Error(failures.map(item=>item.reason.message).join(' · '));
  status.textContent=`${scene.floors?.length ? 'Full building' : scene.floor} ready · first draw ${(firstFrame/1000).toFixed(2)} s · initial layers ${((performance.now()-started)/1000).toFixed(2)} s`;
}

boot().catch(error=>{ status.textContent=error.message; });
