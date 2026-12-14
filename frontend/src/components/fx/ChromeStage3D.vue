<template>
  <div
    ref="rootRef"
    class="pointer-events-none select-none overflow-hidden"
    aria-hidden="true"
  >
    <canvas
      v-if="useWebGL"
      ref="canvasRef"
      class="block h-full w-full"
    />
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue';
import {
  ACESFilmicToneMapping,
  BufferGeometry,
  Color,
  DirectionalLight,
  DoubleSide,
  Float32BufferAttribute,
  Group,
  HemisphereLight,
  Mesh,
  MeshBasicMaterial,
  MeshPhysicalMaterial,
  OctahedronGeometry,
  PMREMGenerator,
  PerspectiveCamera,
  PlaneGeometry,
  Scene,
  WebGLRenderer,
} from 'three';
import { themeStore } from '@/store/themeStore';
import { usePerformanceTier } from '@/composables/usePerformanceTier';

const props = defineProps({
  preset: {
    type: String,
    default: 'hero',
    validator: (v) => ['hero', 'tier'].includes(v),
  },
  tierKey: { type: String, default: 'unrated' },
});

const TIER_CHROME_TINTS_LIGHT = {
  diamond: { main: '#F2FEFF', accent: '#E0DEFF', ring: '#CFFBF6' },
  platinum: { main: '#F4F8FF', accent: '#DCEBFF', ring: '#CFDFF6' },
  gold: { main: '#FFFBEB', accent: '#FEF08A', ring: '#FDE068' },
  silver: { main: '#F8FAFC', accent: '#E5ECF5', ring: '#D5E0EE' },
  bronze: { main: '#FFF7ED', accent: '#FED7AA', ring: '#F2C094' },
  dirt: { main: '#F7F2EC', accent: '#E6DACD', ring: '#D4C3B2' },
  unrated: { main: '#F6F8FF', accent: '#A8F7BC', ring: '#FFC2D9' },
};

const TIER_CHROME_TINTS_DARK = {
  diamond: { main: '#BCEFEA', accent: '#A8A3F5', ring: '#6AE4DD' },
  platinum: { main: '#C4D9F7', accent: '#9AB8E8', ring: '#83ADEB' },
  gold: { main: '#F7DF8A', accent: '#EBB63D', ring: '#D8A224' },
  silver: { main: '#CFDCEB', accent: '#A8BDD6', ring: '#89A1BF' },
  bronze: { main: '#EBC29D', accent: '#D88D56', ring: '#BA713E' },
  dirt: { main: '#D4C0AC', accent: '#B89574', ring: '#8F6E51' },
  unrated: { main: '#DCE6FF', accent: '#3DF066', ring: '#FF5C97' },
};

const {
  perfState,
  canUseWebGL,
  getTargetDpr,
  getTargetFps,
  reportSlowFrameWindow,
} = usePerformanceTier();

const rootRef = ref(null);
const canvasRef = ref(null);
const webglFailed = ref(false);

const useWebGL = computed(() => canUseWebGL.value && !webglFailed.value);

let renderer = null;
let gl = null;
let scene = null;
let camera = null;
let envRT = null;
let rootGroup = null;
let mainStarMesh = null;
let satStarA = null;
let crownGroup = null;
let diamondMesh = null;

let mainMaterial = null;
let accentMaterial = null;
let ringMaterial = null;
const geometries = [];
const materials = [];
const lights = [];
const meshBasePos = new Map();

let boundCanvas = null;
let rafId = null;
let resizeObserver = null;
let intersectionObserver = null;
let isIntersecting = true;
let hasNonZeroSize = false;
let isTabHidden = typeof document !== 'undefined' ? document.hidden : false;
let contextLost = false;
let isUnmounted = false;
let initToken = 0;

let lastRenderTime = 0;
let nextAllowedTime = 0;
let startTime = 0;
let pausedAt = 0;
let accumulatedPause = 0;
let fpsWindowStart = 0;
let fpsFrameCount = 0;

const targetColorMain = new Color(TIER_CHROME_TINTS_LIGHT.unrated.main);
const targetColorAccent = new Color(TIER_CHROME_TINTS_LIGHT.unrated.accent);
const targetColorRing = new Color(TIER_CHROME_TINTS_LIGHT.unrated.ring);

function syncTierTargets() {
  const key = String(props.tierKey || 'unrated').toLowerCase();
  const dark = themeStore.isDark.value;
  const map = dark ? TIER_CHROME_TINTS_DARK : TIER_CHROME_TINTS_LIGHT;
  const pal = map[key] || map.unrated;
  targetColorMain.set(pal.main);
  targetColorAccent.set(pal.accent);
  targetColorRing.set(pal.ring);
  const envIntensity = dark ? 1.18 : 1.45;
  if (mainMaterial) mainMaterial.envMapIntensity = envIntensity;
  if (accentMaterial) accentMaterial.envMapIntensity = envIntensity;
  if (ringMaterial) ringMaterial.envMapIntensity = envIntensity;
}

syncTierTargets();

watch(() => [props.tierKey, themeStore.isDark.value], syncTierTargets);

/**
 * Builds a sharp, faceted elongated 4-point chrome star geometry (1 : 1.75 aspect).
 * Uses non-indexed flat-faceted triangles so every bevel catches studio highlights crisply.
 */
function createElongatedStarGeometry(rx = 0.62, ry = 1.08, rz = 0.24) {
  const waistX = rx * 0.23;
  const waistY = ry * 0.21;
  const shoulderX = rx * 0.36;
  const shoulderY = ry * 0.34;

  // 16-point concave silhouette around Z = 0
  const ring = [
    [0, ry, 0],
    [rx * 0.08, shoulderY * 1.15, 0],
    [waistX, waistY, 0],
    [shoulderX * 1.15, ry * 0.08, 0],
    [rx, 0, 0],
    [shoulderX * 1.15, -ry * 0.08, 0],
    [waistX, -waistY, 0],
    [rx * 0.08, -shoulderY * 1.15, 0],
    [0, -ry, 0],
    [-rx * 0.08, -shoulderY * 1.15, 0],
    [-waistX, -waistY, 0],
    [-shoulderX * 1.15, -ry * 0.08, 0],
    [-rx, 0, 0],
    [-shoulderX * 1.15, ry * 0.08, 0],
    [-waistX, waistY, 0],
    [-rx * 0.08, shoulderY * 1.15, 0],
  ];

  const positions = [];
  const frontApex = [0, 0, rz];
  const backApex = [0, 0, -rz];

  for (let i = 0; i < ring.length; i += 1) {
    const a = ring[i];
    const b = ring[(i + 1) % ring.length];

    // Front bevel facet (CCW facing +Z)
    positions.push(
      frontApex[0], frontApex[1], frontApex[2],
      b[0], b[1], b[2],
      a[0], a[1], a[2]
    );

    // Back bevel facet (CCW facing -Z)
    positions.push(
      backApex[0], backApex[1], backApex[2],
      a[0], a[1], a[2],
      b[0], b[1], b[2]
    );
  }

  const geom = new BufferGeometry();
  geom.setAttribute('position', new Float32BufferAttribute(positions, 3));
  geom.computeVertexNormals();
  geometries.push(geom);
  return geom;
}

/**
 * Sculptural 3D flared 5-peak hollow street crown shell with 5 octahedron peak jewels.
 */
function createStreetCrownGroup(bodyMat, jewelMat) {
  const segments = 60;
  const peaks = 5;
  const baseRadius = 0.25;
  const flare = 0.26;
  const thickness = 0.048;
  const yBot = -0.11;
  const yValley = 0.06;
  const yPeak = 0.27;

  const topY = (th) =>
    yValley + (yPeak - yValley) * Math.pow(Math.abs(Math.cos((th * peaks) / 2)), 2.2);

  const radAt = (y) => {
    const u = Math.max(0, Math.min(1, (y - yBot) / (yPeak - yBot)));
    return baseRadius * (1 + flare * u);
  };

  const positions = [];
  const pushTri = (a, b, c) => {
    positions.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
  };

  for (let i = 0; i < segments; i += 1) {
    const t0 = (i / segments) * Math.PI * 2;
    const t1 = ((i + 1) / segments) * Math.PI * 2;
    const c0 = Math.cos(t0);
    const s0 = Math.sin(t0);
    const c1 = Math.cos(t1);
    const s1 = Math.sin(t1);

    const yT0 = topY(t0);
    const yT1 = topY(t1);

    const rOB = radAt(yBot);
    const rIB = rOB - thickness;
    const rOT0 = radAt(yT0);
    const rIT0 = rOT0 - thickness;
    const rOT1 = radAt(yT1);
    const rIT1 = rOT1 - thickness;

    const oB0 = [rOB * c0, yBot, rOB * s0];
    const oB1 = [rOB * c1, yBot, rOB * s1];
    const oT0 = [rOT0 * c0, yT0, rOT0 * s0];
    const oT1 = [rOT1 * c1, yT1, rOT1 * s1];

    const iB0 = [rIB * c0, yBot, rIB * s0];
    const iB1 = [rIB * c1, yBot, rIB * s1];
    const iT0 = [rIT0 * c0, yT0, rIT0 * s0];
    const iT1 = [rIT1 * c1, yT1, rIT1 * s1];

    // Outer wall (CCW outward)
    pushTri(oB0, oT0, oB1);
    pushTri(oT0, oT1, oB1);

    // Inner wall (CCW inward)
    pushTri(iB0, iB1, iT0);
    pushTri(iT0, iB1, iT1);

    // Top bevel rim (+Y)
    pushTri(oT0, iT0, oT1);
    pushTri(iT0, iT1, oT1);

    // Bottom rim (-Y)
    pushTri(oB0, oB1, iB0);
    pushTri(iB0, oB1, iB1);
  }

  const crownGeom = new BufferGeometry();
  crownGeom.setAttribute('position', new Float32BufferAttribute(positions, 3));
  crownGeom.computeVertexNormals();
  geometries.push(crownGeom);

  const group = new Group();
  group.add(new Mesh(crownGeom, bodyMat));

  const jewelGeom = new OctahedronGeometry(0.036, 0);
  geometries.push(jewelGeom);
  const yJewel = yPeak + 0.042;
  const rJewel = radAt(yPeak) - thickness * 0.45;

  for (let k = 0; k < peaks; k += 1) {
    const th = (k / peaks) * Math.PI * 2;
    const jewel = new Mesh(jewelGeom, jewelMat);
    jewel.position.set(rJewel * Math.cos(th), yJewel, rJewel * Math.sin(th));
    group.add(jewel);
  }

  group.rotation.x = 0.28;
  group.rotation.z = -0.14;
  return group;
}

/**
 * 8-sided brilliant-cut faceted liquid-chrome diamond crystal (non-indexed for crisp bevels).
 */
function createChromeDiamondGeometry(radius = 0.24, topH = 0.14, bottomH = 0.36, sides = 8) {
  const rTab = radius * 0.56;
  const yUG = 0.02;
  const yLG = -0.02;
  const tC = [0, topH, 0];
  const bC = [0, -bottomH, 0];

  const positions = [];
  const pushTri = (a, b, c) => {
    positions.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
  };

  for (let i = 0; i < sides; i += 1) {
    const t0 = (i / sides) * Math.PI * 2;
    const t1 = ((i + 1) / sides) * Math.PI * 2;
    const c0 = Math.cos(t0);
    const s0 = Math.sin(t0);
    const c1 = Math.cos(t1);
    const s1 = Math.sin(t1);

    const tab0 = [rTab * c0, topH, rTab * s0];
    const tab1 = [rTab * c1, topH, rTab * s1];
    const ug0 = [radius * c0, yUG, radius * s0];
    const ug1 = [radius * c1, yUG, radius * s1];
    const lg0 = [radius * c0, yLG, radius * s0];
    const lg1 = [radius * c1, yLG, radius * s1];

    // Top table fan (+Y)
    pushTri(tC, tab1, tab0);
    // Upper crown sloped facets
    pushTri(ug0, tab0, ug1);
    pushTri(tab0, tab1, ug1);
    // Thin girdle facets
    pushTri(lg0, ug0, lg1);
    pushTri(ug0, ug1, lg1);
    // Lower pavilion facets
    pushTri(lg0, lg1, bC);
  }

  const geom = new BufferGeometry();
  geom.setAttribute('position', new Float32BufferAttribute(positions, 3));
  geom.computeVertexNormals();
  geometries.push(geom);
  return geom;
}

/**
 * Generates an inline high-key white-cyclorama studio environment map via PMREMGenerator.
 * Luminous softboxes eliminate pitch-black facet reflections while keeping crisp liquid-silver contours.
 */
function buildStudioEnvMap(r) {
  const studio = new Scene();
  studio.background = new Color('#8FA4CF');

  const tmpGeoms = [];
  const tmpMats = [];

  const addPanel = (colorHex, intensity, pos, scale, rot) => {
    const g = new PlaneGeometry(1, 1);
    const col = new Color(colorHex).multiplyScalar(intensity);
    const m = new MeshBasicMaterial({ color: col, side: DoubleSide });
    tmpGeoms.push(g);
    tmpMats.push(m);
    const panel = new Mesh(g, m);
    panel.position.set(pos[0], pos[1], pos[2]);
    panel.scale.set(scale[0], scale[1], 1);
    if (rot) panel.rotation.set(rot[0], rot[1], rot[2]);
    studio.add(panel);
  };

  // Large overhead key softbox for dazzling silver-mirror specular peaks
  addPanel('#FFFFFF', 3.4, [0, 7, 1.5], [16, 13], [Math.PI / 2, 0, 0]);
  // Crisp front-left white poster softbox
  addPanel('#F7FAFF', 2.6, [-7.5, 2.2, 4.5], [9, 13], [0, Math.PI / 2.25, 0]);
  // Cool pearl fill panel on right
  addPanel('#EEF6FF', 2.4, [7.5, 2.0, 4.0], [9, 13], [0, -Math.PI / 2.25, 0]);
  // Cool cobalt-ice floor bounce
  addPanel('#DCE6FF', 1.75, [0, -7, 2], [16, 12], [-Math.PI / 2, 0, 0]);

  // Chromatic dispersion accent ribbons (prism cyan, cobalt blue, spray green, hot pink)
  addPanel('#5DF2EB', 2.2, [4.2, 4.2, -5.5], [9, 5], [Math.PI / 5, 0, 0]);
  addPanel('#2E66FF', 2.4, [-4.2, -3.2, -5.0], [9, 5], [-Math.PI / 5, 0, 0]);
  addPanel('#32E05B', 2.1, [6.0, -3.5, 3.2], [7, 5.5], [0, -Math.PI / 2.5, 0]);
  addPanel('#FF4D8D', 2.2, [-6.0, 3.5, -3.0], [7, 4.2], [0, Math.PI / 2.8, 0]);

  // Defined cobalt-graphite horizon reflection bands for unmistakable liquid-chrome bevels (no pitch-black void)
  addPanel('#25365C', 0.9, [0, -1.3, -6.8], [16, 2.3], [0, 0, 0]);
  addPanel('#1E2A4D', 0.9, [0, 1.4, 6.8], [16, 2.1], [0, 0, 0]);

  const pmrem = new PMREMGenerator(r);
  pmrem.compileEquirectangularShader();
  const rt = pmrem.fromScene(studio, 0.032);
  pmrem.dispose();

  tmpGeoms.forEach((g) => g.dispose());
  tmpMats.forEach((m) => m.dispose());
  return rt;
}

function makeChromeMaterial(hexColor) {
  const mat = new MeshPhysicalMaterial({
    color: new Color(hexColor),
    metalness: 0.93,
    roughness: 0.085,
    clearcoat: 1.0,
    clearcoatRoughness: 0.06,
    iridescence: 0.92,
    iridescenceIOR: 1.38,
    iridescenceThicknessRange: [160, 480],
    envMapIntensity: themeStore.isDark.value ? 1.18 : 1.45,
  });
  materials.push(mat);
  return mat;
}

function getVisibleBoundsAtZ(z = 0) {
  if (!camera) return { halfW: 3.5, halfH: 2.3 };
  const dist = camera.position.z - z;
  const vFov = (camera.fov * Math.PI) / 180;
  const halfH = Math.tan(vFov / 2) * dist;
  const halfW = halfH * camera.aspect;
  return { halfW, halfH };
}

function clamp(v, min, max) {
  return min <= max ? Math.max(min, Math.min(max, v)) : (min + max) * 0.5;
}

function setClampedMeshPos(mesh, desiredX, desiredY, z, radX, radY, maxXOverride = Infinity) {
  if (!mesh) return;
  const { halfW, halfH } = getVisibleBoundsAtZ(z);
  const safety = 0.28;
  const minX = -halfW + radX + safety;
  const maxX = Math.min(halfW - radX - safety, maxXOverride);
  const minY = -halfH + radY + safety;
  const maxY = halfH - radY - safety;
  const x = clamp(desiredX, minX, maxX);
  const y = clamp(desiredY, minY, maxY);
  mesh.position.set(x, y, z);
  meshBasePos.set(mesh, { x, y, z });
}

function updateMeshLayout() {
  if (!camera) return;

  if (props.preset === 'tier') {
    if (mainStarMesh) {
      const { halfW, halfH } = getVisibleBoundsAtZ(0.10);
      setClampedMeshPos(mainStarMesh, halfW * 0.87, halfH * 0.48, 0.10, 0.36, 0.58);
    }
    if (diamondMesh) {
      const { halfW, halfH } = getVisibleBoundsAtZ(0.14);
      setClampedMeshPos(diamondMesh, -halfW * 0.87, -halfH * 0.36, 0.14, 0.32, 0.42);
    }
    if (crownGroup) {
      const { halfW, halfH } = getVisibleBoundsAtZ(0.12);
      setClampedMeshPos(crownGroup, halfW * 0.86, -halfH * 0.42, 0.12, 0.42, 0.42);
    }
    if (satStarA) {
      const { halfW, halfH } = getVisibleBoundsAtZ(0.18);
      setClampedMeshPos(satStarA, -halfW * 0.85, halfH * 0.52, 0.18, 0.24, 0.36);
    }
    return;
  }

  if (mainStarMesh) {
    const { halfW, halfH } = getVisibleBoundsAtZ(0.15);
    setClampedMeshPos(mainStarMesh, halfW * 0.06, halfH * 0.34, 0.15, 0.40, 0.66);
  }
  if (crownGroup) {
    const { halfW, halfH } = getVisibleBoundsAtZ(0.12);
    setClampedMeshPos(crownGroup, halfW * 0.04, -halfH * 0.44, 0.12, 0.46, 0.46);
  }
  if (diamondMesh) {
    const { halfW, halfH } = getVisibleBoundsAtZ(0.16);
    setClampedMeshPos(diamondMesh, halfW * 0.84, halfH * 0.54, 0.16, 0.32, 0.42, halfW - 0.58);
  }
  if (satStarA) {
    const { halfW, halfH } = getVisibleBoundsAtZ(0.20);
    setClampedMeshPos(satStarA, -halfW * 0.88, halfH * 0.68, 0.20, 0.22, 0.34);
  }
}

function buildSceneContent() {
  rootGroup = new Group();
  scene.add(rootGroup);

  const hemiLight = new HemisphereLight('#FFFFFF', '#E6EEFF', 0.95);
  scene.add(hemiLight);
  lights.push(hemiLight);

  const keyLight = new DirectionalLight('#FFFFFF', 1.25);
  keyLight.position.set(4, 6, 6);
  scene.add(keyLight);
  lights.push(keyLight);

  const fillLight = new DirectionalLight('#E8F3FF', 0.75);
  fillLight.position.set(-5, 2, 5);
  scene.add(fillLight);
  lights.push(fillLight);

  const rimLight = new DirectionalLight('#D6FFE0', 0.55);
  rimLight.position.set(5, -4, 3);
  scene.add(rimLight);
  lights.push(rimLight);

  mainMaterial = makeChromeMaterial(targetColorMain.getHex());
  accentMaterial = makeChromeMaterial(targetColorAccent.getHex());
  ringMaterial = makeChromeMaterial(targetColorRing.getHex());

  if (props.preset === 'tier') {
    const starBigGeom = createElongatedStarGeometry(0.27, 0.48, 0.11);
    const starSmallGeom = createElongatedStarGeometry(0.15, 0.27, 0.07);
    const diamondGeom = createChromeDiamondGeometry(0.22, 0.12, 0.33, 8);

    mainStarMesh = new Mesh(starBigGeom, mainMaterial);
    mainStarMesh.rotation.set(0.08, -0.2, -0.06);
    rootGroup.add(mainStarMesh);

    diamondMesh = new Mesh(diamondGeom, ringMaterial);
    diamondMesh.rotation.set(0.12, 0, 0.16);
    rootGroup.add(diamondMesh);

    crownGroup = createStreetCrownGroup(accentMaterial, mainMaterial);
    crownGroup.scale.setScalar(0.88);
    rootGroup.add(crownGroup);

    satStarA = new Mesh(starSmallGeom, accentMaterial);
    satStarA.rotation.set(0.14, 0.6, 0.12);
    rootGroup.add(satStarA);
  } else {
    const primaryGeom = createElongatedStarGeometry(0.31, 0.56, 0.13);
    const satGeomA = createElongatedStarGeometry(0.16, 0.29, 0.07);
    const diamondGeom = createChromeDiamondGeometry(0.23, 0.13, 0.34, 8);

    mainStarMesh = new Mesh(primaryGeom, mainMaterial);
    mainStarMesh.rotation.set(0.08, -0.2, -0.06);
    rootGroup.add(mainStarMesh);

    crownGroup = createStreetCrownGroup(accentMaterial, mainMaterial);
    rootGroup.add(crownGroup);

    diamondMesh = new Mesh(diamondGeom, ringMaterial);
    diamondMesh.rotation.set(0.12, 0, 0.16);
    rootGroup.add(diamondMesh);

    satStarA = new Mesh(satGeomA, accentMaterial);
    satStarA.rotation.set(0.14, 0.6, 0.12);
    rootGroup.add(satStarA);
  }

  updateMeshLayout();
}

function updateRendererSize() {
  if (!renderer || !camera || !rootRef.value) return;
  const rect = rootRef.value.getBoundingClientRect();
  const w = Math.round(rect.width);
  const h = Math.round(rect.height);
  hasNonZeroSize = w > 4 && h > 4;
  if (!hasNonZeroSize) {
    stopLoop();
    return;
  }

  const dpr = getTargetDpr();
  renderer.setPixelRatio(dpr);
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  updateMeshLayout();

  if (shouldRunLoop() && rafId === null) {
    startLoop();
  }
}

function shouldRunLoop() {
  return Boolean(
    renderer &&
      scene &&
      camera &&
      useWebGL.value &&
      isIntersecting &&
      hasNonZeroSize &&
      !isTabHidden &&
      !contextLost
  );
}

function stopLoop() {
  if (rafId !== null) {
    cancelAnimationFrame(rafId);
    rafId = null;
  }
  if (!pausedAt && startTime) {
    pausedAt = performance.now();
  }
}

function resetFpsCounters(now) {
  fpsWindowStart = now;
  fpsFrameCount = 0;
  lastRenderTime = now;
  nextAllowedTime = now;
}

function renderTick(now) {
  rafId = null;
  if (!shouldRunLoop()) return;

  const targetFps = getTargetFps();
  if (targetFps <= 0) return;

  const minInterval = 1000 / targetFps;
  if (nextAllowedTime && now + 1.0 < nextAllowedTime) {
    rafId = requestAnimationFrame(renderTick);
    return;
  }

  if (!nextAllowedTime || now - nextAllowedTime > minInterval * 2.5) {
    nextAllowedTime = now + minInterval;
  } else {
    nextAllowedTime += minInterval;
  }

  const dt = lastRenderTime ? Math.min(0.1, (now - lastRenderTime) / 1000) : 0.016;
  lastRenderTime = now;

  const t = (now - startTime - accumulatedPause) / 1000;

  // Smooth color morphing for tier transitions
  const colorLerp = 1 - Math.exp(-dt * 4.0);
  if (mainMaterial) mainMaterial.color.lerp(targetColorMain, colorLerp);
  if (accentMaterial) accentMaterial.color.lerp(targetColorAccent, colorLerp);
  if (ringMaterial) ringMaterial.color.lerp(targetColorRing, colorLerp);

  if (mainStarMesh) {
    const base = meshBasePos.get(mainStarMesh);
    mainStarMesh.rotation.y = -0.2 + t * 0.55;
    mainStarMesh.rotation.z = -0.06 + Math.sin(t * 0.9) * 0.05;
    if (base) mainStarMesh.position.y = base.y + Math.sin(t * 1.15) * 0.055;
  }

  if (crownGroup) {
    const base = meshBasePos.get(crownGroup);
    crownGroup.rotation.y = 0.4 + t * 0.45;
    if (base) crownGroup.position.y = base.y + Math.cos(t * 1.05 + 0.6) * 0.055;
  }

  if (diamondMesh) {
    const base = meshBasePos.get(diamondMesh);
    diamondMesh.rotation.y = -t * 0.58;
    if (base) diamondMesh.position.y = base.y + Math.sin(t * 1.25 + 1.2) * 0.055;
  }

  if (satStarA) {
    const base = meshBasePos.get(satStarA);
    satStarA.rotation.y = 0.6 - t * 0.72;
    satStarA.rotation.x = 0.14 + Math.cos(t * 1.1) * 0.09;
    if (base) satStarA.position.y = base.y + Math.cos(t * 1.4) * 0.055;
  }

  renderer.render(scene, camera);

  fpsFrameCount += 1;
  if (!fpsWindowStart) {
    fpsWindowStart = now;
  } else {
    const windowElapsed = now - fpsWindowStart;
    if (windowElapsed >= 2200) {
      const avgFps = (fpsFrameCount * 1000) / windowElapsed;
      fpsWindowStart = now;
      fpsFrameCount = 0;
      if (avgFps < 30) {
        reportSlowFrameWindow();
      }
    }
  }

  if (shouldRunLoop()) {
    rafId = requestAnimationFrame(renderTick);
  }
}

function startLoop() {
  if (!shouldRunLoop() || rafId !== null) return;
  const now = performance.now();
  if (!startTime) {
    startTime = now;
  } else if (pausedAt) {
    accumulatedPause += now - pausedAt;
    pausedAt = 0;
  }
  resetFpsCounters(now);
  rafId = requestAnimationFrame(renderTick);
}

function onVisibilityChange() {
  isTabHidden = document.hidden;
  if (isTabHidden) {
    stopLoop();
  } else {
    startLoop();
  }
}

function onContextLost(e) {
  e.preventDefault();
  contextLost = true;
  stopLoop();
}

function onContextRestored() {
  contextLost = false;
  startLoop();
}

function destroyThree() {
  initToken += 1;
  stopLoop();

  if (resizeObserver) {
    resizeObserver.disconnect();
    resizeObserver = null;
  }
  if (intersectionObserver) {
    intersectionObserver.disconnect();
    intersectionObserver = null;
  }
  if (typeof document !== 'undefined') {
    document.removeEventListener('visibilitychange', onVisibilityChange);
  }
  if (boundCanvas) {
    boundCanvas.removeEventListener('webglcontextlost', onContextLost);
    boundCanvas.removeEventListener('webglcontextrestored', onContextRestored);
    boundCanvas = null;
  }

  for (const g of geometries) {
    g.dispose();
  }
  geometries.length = 0;

  for (const m of materials) {
    m.dispose();
  }
  materials.length = 0;

  for (const l of lights) {
    l.dispose?.();
  }
  lights.length = 0;

  if (scene) {
    scene.environment = null;
    scene.clear();
  }

  if (envRT) {
    envRT.dispose();
    envRT = null;
  }

  if (renderer) {
    renderer.dispose();
  }

  if (gl) {
    try {
      gl.getExtension('WEBGL_lose_context')?.loseContext();
    } catch {
      // Ignore context disposal errors
    }
  }

  mainStarMesh = null;
  satStarA = null;
  crownGroup = null;
  diamondMesh = null;
  meshBasePos.clear();
  mainMaterial = null;
  accentMaterial = null;
  ringMaterial = null;
  rootGroup = null;
  scene = null;
  camera = null;
  gl = null;
  renderer = null;
}

async function initThree() {
  if (isUnmounted || !useWebGL.value || renderer) return;
  const myToken = ++initToken;
  await nextTick();
  if (
    isUnmounted ||
    myToken !== initToken ||
    !useWebGL.value ||
    renderer ||
    !canvasRef.value ||
    !rootRef.value
  ) {
    return;
  }

  contextLost = false;
  isIntersecting = true;
  isTabHidden = typeof document !== 'undefined' ? document.hidden : false;

  try {
    const powerPreference = perfState.tier === 'balanced' ? 'low-power' : 'default';
    renderer = new WebGLRenderer({
      canvas: canvasRef.value,
      alpha: true,
      antialias: true,
      powerPreference,
    });
    gl = renderer.getContext();
    if (!gl) {
      throw new Error('WebGL context unavailable');
    }

    renderer.toneMapping = ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.12;

    boundCanvas = canvasRef.value;
    boundCanvas.addEventListener('webglcontextlost', onContextLost, false);
    boundCanvas.addEventListener('webglcontextrestored', onContextRestored, false);

    scene = new Scene();
    const rect = rootRef.value.getBoundingClientRect();
    const aspect = Math.max(1, rect.width) / Math.max(1, rect.height);
    camera = new PerspectiveCamera(34, aspect, 0.1, 40);
    camera.position.set(0, 0, 7.6);

    envRT = buildStudioEnvMap(renderer);
    scene.environment = envRT.texture;

    buildSceneContent();
    updateRendererSize();

    resizeObserver = new ResizeObserver(() => {
      updateRendererSize();
    });
    resizeObserver.observe(rootRef.value);

    intersectionObserver = new IntersectionObserver(
      (entries) => {
        const entry = entries[0];
        if (!entry) return;
        isIntersecting = entry.isIntersecting;
        if (isIntersecting) {
          startLoop();
        } else {
          stopLoop();
        }
      },
      { threshold: 0.01 }
    );
    intersectionObserver.observe(rootRef.value);

    document.addEventListener('visibilitychange', onVisibilityChange);

    startLoop();
  } catch {
    webglFailed.value = true;
    destroyThree();
  }
}

watch(
  () => perfState.tier,
  (newTier) => {
    if (newTier === 'low' || !useWebGL.value) {
      destroyThree();
    } else if (renderer) {
      updateRendererSize();
      resetFpsCounters(performance.now());
    }
  }
);

watch(useWebGL, (enabled) => {
  if (enabled && !renderer) {
    initThree();
  } else if (!enabled && renderer) {
    destroyThree();
  }
});

onMounted(() => {
  if (useWebGL.value) {
    initThree();
  }
});

onUnmounted(() => {
  isUnmounted = true;
  destroyThree();
});
</script>
