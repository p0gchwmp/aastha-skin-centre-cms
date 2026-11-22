import { Mesh, Program, Renderer, Triangle } from 'ogl';

const vertex = `
attribute vec2 uv;
attribute vec2 position;
varying vec2 surface;
void main() {
  surface = uv;
  gl_Position = vec4(position, 0.0, 1.0);
}`;
const fragment = `
precision mediump float;
varying vec2 surface;
uniform float light;
float grain(vec2 p) {
  return fract(sin(dot(p, vec2(21.87, 15.31))) * 4375.14);
}
void main() {
  vec2 uv = surface;
  float weave = sin(uv.x * 480.0) * sin(uv.y * 390.0);
  float ray = (uv.x - light + (uv.y - .5) * .38) * 3.2;
  float beam = exp(-ray * ray);
  float edge = smoothstep(0.0, .09, min(uv.x, 1.0-uv.x));
  vec3 linen = vec3(.12, .24, .20) + (beam * .20 + weave * .018 + grain(gl_FragCoord.xy) * .026) * edge;
  float rule = 1.0 - smoothstep(.002, .006, abs(uv.y - .24));
  gl_FragColor = vec4(mix(linen, vec3(.68, .57, .40), rule * .55), 1.0);
}`;

export function paperSurface(swatch, lost) {
  const canvas = document.createElement('canvas');
  const attributes = { alpha: false, antialias: false, depth: false };
  if (!(canvas.getContext('webgl2', attributes) || canvas.getContext('webgl', attributes))) {
    throw new Error('WebGL unavailable');
  }
  const renderer = new Renderer({ canvas, ...attributes, dpr: Math.min(devicePixelRatio, 1.5) });
  const { gl } = renderer;
  if (!gl?.getParameter) throw new Error('WebGL unavailable');
  const geometry = new Triangle(gl);
  const program = new Program(gl, { vertex, fragment, uniforms: { light: { value: .42 } } });
  const mesh = new Mesh(gl, { geometry, program });
  const draw = light => {
    program.uniforms.light.value = light;
    renderer.render({ scene: mesh });
  };
  swatch.append(canvas);
  const resize = () => {
    renderer.setSize(swatch.clientWidth, swatch.clientHeight);
    draw(program.uniforms.light.value);
  };
  const observer = new ResizeObserver(resize);
  observer.observe(swatch);
  const contextLost = event => { event.preventDefault(); lost(); };
  canvas.addEventListener('webglcontextlost', contextLost);
  resize();
  return {
    draw,
    destroy() {
      observer.disconnect();
      canvas.removeEventListener('webglcontextlost', contextLost);
      geometry.remove();
      program.remove();
      canvas.remove();
      gl.getExtension('WEBGL_lose_context')?.loseContext();
    },
  };
}
