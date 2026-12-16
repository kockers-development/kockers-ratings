<template>
  <div
    ref="rootRef"
    class="relative flex select-none items-center justify-center overflow-hidden"
    :class="[
      sizeBoxClass,
      shouldUseWebGL && interactive ? 'cursor-grab active:cursor-grabbing' : '',
    ]"
    @pointerdown="onPointerDown"
    @dblclick="resetRotation"
  >
    <!-- Ambient Tier / Season Radial Glow -->
    <div
      class="pointer-events-none absolute inset-4 rounded-full opacity-45 blur-xl transition-opacity duration-300"
      :style="{
        background: `radial-gradient(circle, ${tierMeta.rimHex} 0%, ${asset.palette.primary} 42%, transparent 74%)`,
      }"
      aria-hidden="true"
    />

    <!-- Three.js WebGL Canvas (only in webgl/interactive mode when WebGL allowed) -->
    <canvas
      v-if="shouldUseWebGL"
      ref="canvasRef"
      class="relative z-10 block h-full w-full touch-none"
    />

    <!-- Volumetric 3D-Styled SVG Trophy (Card Grid Mode & Low-FX Fallback) -->
    <svg
      v-else
      viewBox="0 0 200 220"
      class="relative z-10 h-full w-full overflow-visible drop-shadow-[0_10px_14px_rgba(8,17,43,0.38)] transition-transform duration-300 group-hover:-translate-y-1 group-hover:scale-[1.04]"
      role="img"
      :aria-label="trophyTitle"
    >
      <defs>
        <linearGradient :id="`t-body-${uid}`" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" :stop-color="asset.palette.metal" />
          <stop offset="48%" :stop-color="asset.palette.primary" />
          <stop offset="100%" :stop-color="asset.palette.secondary" />
        </linearGradient>
        <linearGradient :id="`t-rim-${uid}`" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" :stop-color="tierMeta.rimHex" />
          <stop offset="100%" :stop-color="asset.palette.secondary" />
        </linearGradient>
        <linearGradient :id="`t-base-${uid}`" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#1E293B" />
          <stop offset="50%" stop-color="#475569" />
          <stop offset="100%" stop-color="#0F172A" />
        </linearGradient>
      </defs>

      <!-- Orbital Back Ring -->
      <ellipse
        v-if="asset.orbitStyle.count >= 1"
        cx="100"
        cy="95"
        rx="68"
        ry="22"
        fill="none"
        :stroke="tierMeta.rimHex"
        stroke-width="3"
        stroke-opacity="0.7"
        :transform="`rotate(${Math.round(asset.orbitStyle.tiltZ * 45)} 100 95)`"
      />
      <ellipse
        v-if="asset.orbitStyle.count >= 2"
        cx="100"
        cy="95"
        rx="58"
        ry="18"
        fill="none"
        :stroke="asset.palette.emissive"
        stroke-width="2"
        stroke-dasharray="6 4"
        stroke-opacity="0.75"
        :transform="`rotate(${Math.round(-asset.orbitStyle.tiltX * 55)} 100 95)`"
      />

      <!-- Side Handles (if archetype has handles) -->
      <g v-if="asset.orbitStyle.hasHandles" stroke="#0B1536" stroke-width="3" :fill="`url(#t-rim-${uid})`">
        <path d="M62 66 C34 62, 34 106, 66 106 L69 96 C49 96, 49 74, 65 76 Z" />
        <path d="M138 66 C166 62, 166 106, 134 106 L131 96 C151 96, 151 74, 135 76 Z" />
      </g>

      <!-- Unique Silhouette Body by Archetype -->
      <g stroke="#0B1536" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round">
        <!-- Obelisk / Diamond Spire / Aurora Pillar -->
        <template v-if="['obelisk', 'diamond_spire', 'aurora_pillar'].includes(asset.archetype)">
          <polygon points="100,20 124,62 116,154 84,154 76,62" :fill="`url(#t-body-${uid})`" />
          <polygon points="100,20 124,62 100,154" fill="#FFFFFF" fill-opacity="0.22" stroke="none" />
          <polygon points="100,52 108,84 100,122 92,84" :fill="asset.palette.emissive" />
        </template>

        <!-- Spray Can -->
        <template v-else-if="asset.archetype === 'spray_can'">
          <rect x="70" y="64" width="60" height="90" rx="12" :fill="`url(#t-body-${uid})`" />
          <path d="M74 64 C78 46, 122 46, 126 64 Z" :fill="asset.palette.metal" />
          <rect x="91" y="32" width="18" height="16" rx="4" :fill="tierMeta.rimHex" />
          <circle cx="100" cy="39" r="3" fill="#0B1536" />
          <rect x="76" y="88" width="48" height="32" rx="6" fill="#0B1536" fill-opacity="0.3" />
          <polygon points="100,93 105,103 116,104 108,111 110,120 100,115 90,120 92,111 84,104 95,103" :fill="asset.palette.emissive" />
        </template>

        <!-- Chalice / Goblet / Bio Grail -->
        <template v-else-if="['chalice', 'goblet', 'bio_grail'].includes(asset.archetype)">
          <path d="M62 42 H138 L124 106 C118 122, 82 122, 76 106 Z" :fill="`url(#t-body-${uid})`" />
          <rect x="92" y="114" width="16" height="40" rx="6" :fill="`url(#t-rim-${uid})`" />
          <ellipse cx="100" cy="42" rx="38" ry="8" :fill="asset.palette.metal" />
          <polygon points="100,58 110,76 100,92 90,76" :fill="asset.palette.emissive" />
        </template>

        <!-- Crown / Volt Crown / Iron Crest -->
        <template v-else-if="['crown', 'volt_crown', 'iron_crest'].includes(asset.archetype)">
          <path d="M56 122 L48 54 L76 80 L100 32 L124 80 L152 54 L144 122 Z" :fill="`url(#t-body-${uid})`" />
          <rect x="56" y="122" width="88" height="26" rx="10" :fill="`url(#t-rim-${uid})`" />
          <circle cx="100" cy="86" r="11" :fill="asset.palette.emissive" />
          <circle cx="72" cy="100" r="6" :fill="asset.palette.metal" />
          <circle cx="128" cy="100" r="6" :fill="asset.palette.metal" />
        </template>

        <!-- Prism / Synth Pyramid -->
        <template v-else-if="['prism', 'synth_pyramid'].includes(asset.archetype)">
          <polygon points="100,26 146,144 54,144" :fill="`url(#t-body-${uid})`" />
          <polygon points="100,26 146,144 100,144" fill="#0B1536" fill-opacity="0.18" stroke="none" />
          <polygon points="100,58 122,124 78,124" :fill="asset.palette.emissive" fill-opacity="0.7" />
        </template>

        <!-- Helix -->
        <template v-else-if="asset.archetype === 'helix'">
          <path d="M74 36 C128 54, 72 96, 126 118 C90 132, 74 142, 74 152" fill="none" :stroke="asset.palette.primary" stroke-width="11" />
          <path d="M126 36 C72 54, 128 96, 74 118 C110 132, 126 142, 126 152" fill="none" :stroke="asset.palette.secondary" stroke-width="11" />
          <circle cx="100" cy="64" r="10" :fill="asset.palette.emissive" />
          <circle cx="100" cy="112" r="10" :fill="tierMeta.rimHex" />
        </template>

        <!-- Monolith / Lime Tower -->
        <template v-else-if="['monolith', 'lime_tower'].includes(asset.archetype)">
          <polygon points="78,34 122,34 132,152 68,152" :fill="`url(#t-body-${uid})`" />
          <rect x="94" y="48" width="12" height="86" rx="6" :fill="asset.palette.emissive" />
          <line x1="76" y1="80" x2="124" y2="80" stroke="#0B1536" stroke-width="2.5" />
          <line x1="72" y1="114" x2="128" y2="114" stroke="#0B1536" stroke-width="2.5" />
        </template>

        <!-- Torch -->
        <template v-else-if="asset.archetype === 'torch'">
          <polygon points="82,78 118,78 108,154 92,154" :fill="`url(#t-body-${uid})`" />
          <path d="M100 22 C122 44, 126 66, 114 80 L86 80 C74 66, 78 44, 100 22 Z" :fill="asset.palette.emissive" />
          <path d="M100 40 C110 54, 110 68, 100 78 C90 68, 90 54, 100 40 Z" :fill="tierMeta.rimHex" />
        </template>

        <!-- Anvil -->
        <template v-else-if="asset.archetype === 'anvil'">
          <path d="M46 66 H154 L138 92 H120 L126 150 H74 L80 92 H62 Z" :fill="`url(#t-body-${uid})`" />
          <polygon points="100,34 114,56 100,66 86,56" :fill="asset.palette.emissive" />
        </template>

        <!-- Cryo Wing / Mirage Star -->
        <template v-else-if="['cryo_wing', 'mirage_star'].includes(asset.archetype)">
          <polygon points="100,24 115,66 158,66 124,94 136,138 100,112 64,138 76,94 42,66 85,66" :fill="`url(#t-body-${uid})`" />
          <circle cx="100" cy="86" r="15" :fill="asset.palette.emissive" />
          <rect x="93" y="114" width="14" height="40" rx="6" :fill="`url(#t-rim-${uid})`" />
        </template>

        <!-- Solar Orb / Permafrost Core / Horizon Ring -->
        <template v-else-if="['solar_orb', 'permafrost_core', 'horizon_ring'].includes(asset.archetype)">
          <circle cx="100" cy="84" r="38" :fill="`url(#t-body-${uid})`" />
          <circle cx="100" cy="84" r="20" :fill="asset.palette.emissive" />
          <rect x="91" y="120" width="18" height="34" rx="6" :fill="`url(#t-rim-${uid})`" />
        </template>

        <!-- Shield / Forged Gear -->
        <template v-else>
          <path d="M58 44 H142 V94 C142 128 100 152 100 152 C100 152 58 128 58 94 Z" :fill="`url(#t-body-${uid})`" />
          <polygon points="100,60 118,86 100,118 82,86" :fill="asset.palette.emissive" />
        </template>

        <!-- Stepped Trophy Pedestal -->
        <rect x="56" y="152" width="88" height="16" rx="8" :fill="`url(#t-rim-${uid})`" />
        <rect x="42" y="168" width="116" height="24" rx="12" :fill="`url(#t-base-${uid})`" />
        <rect x="70" y="173" width="60" height="14" rx="7" :fill="tierMeta.badgeBg" stroke="#0B1536" stroke-width="2" />
        <text
          x="100"
          y="183.5"
          text-anchor="middle"
          :fill="tierMeta.badgeText"
          font-family="monospace"
          font-size="9"
          font-weight="800"
          stroke="none"
        >
          {{ tierMeta.shortLabel }}
        </text>
      </g>
    </svg>
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue';
import * as THREE from 'three';
import { localeStore } from '@/i18n';
import { usePerformanceTier } from '@/composables/usePerformanceTier';
import {
  getSeasonAsset,
  getSeasonTrophyName,
  getTrophyTierMeta,
} from '@/data/seasonAssets';

const props = defineProps({
  seasonCode: { type: String, default: 'WINTER_2027' },
  tier: { type: String, default: 'SEASON_CHAMPION' },
  mode: {
    type: String,
    default: 'card',
    validator: (v) => ['card', 'webgl', 'interactive'].includes(v),
  },
  size: {
    type: String,
    default: 'md',
    validator: (v) => ['sm', 'md', 'lg', 'xl'].includes(v),
  },
  interactive: { type: Boolean, default: true },
});

const uid = Math.random().toString(36).slice(2, 9);
const { isLowFx, canUseWebGL } = usePerformanceTier();
const rootRef = ref(null);
const canvasRef = ref(null);
const webglFailed = ref(false);

const asset = computed(() => getSeasonAsset(props.seasonCode));
const tierMeta = computed(() => getTrophyTierMeta(props.tier));
const trophyTitle = computed(() =>
  `${getSeasonTrophyName(asset.value, localeStore.isRu.value)} · ${tierMeta.value.shortLabel}`
);

const shouldUseWebGL = computed(
  () =>
    (props.mode === 'webgl' || props.mode === 'interactive') &&
    !isLowFx.value &&
    canUseWebGL.value &&
    !webglFailed.value
);

const sizeBoxClass = computed(() => {
  if (props.size === 'sm') return 'h-24 w-24';
  if (props.size === 'lg') return 'h-56 w-56 sm:h-64 sm:w-64';
  if (props.size === 'xl') return 'h-72 w-72 sm:h-80 sm:w-80';
  return 'h-40 w-40';
});

// Three.js state
let renderer = null;
let scene = null;
let camera = null;
let envRT = null;
let trophyGroup = null;
let orbitMeshes = [];
let particleMeshes = [];
let rafId = null;
let resizeObserver = null;
let intersectionObserver = null;
let isIntersecting = true;
let isUnmounted = false;

const ownedGeometries = [];
const ownedMaterials = [];

// Drag rotation state
let isDragging = false;
let lastPointerX = 0;
let lastPointerY = 0;
let targetRotY = 0.25;
let targetRotX = 0.08;
let currentRotY = 0.25;
let currentRotX = 0.08;
let velY = 0;
let velX = 0;

function trackGeo(g) {
  ownedGeometries.push(g);
  return g;
}

function trackMat(m) {
  ownedMaterials.push(m);
  return m;
}

function disposeSceneObjects() {
  for (const g of ownedGeometries) {
    try {
      g.dispose();
    } catch {
      // ignore
    }
  }
  ownedGeometries.length = 0;

  for (const m of ownedMaterials) {
    try {
      m.dispose();
    } catch {
      // ignore
    }
  }
  ownedMaterials.length = 0;

  if (trophyGroup && scene) {
    scene.remove(trophyGroup);
  }
  trophyGroup = null;
  orbitMeshes = [];
  particleMeshes = [];
}

function createStudioEnvironment(glRenderer) {
  const pmrem = new THREE.PMREMGenerator(glRenderer);
  const envScene = new THREE.Scene();
  envScene.background = new THREE.Color(0x0b1536);

  const panelGeo = new THREE.PlaneGeometry(10, 10);
  const lightMat1 = new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide });
  const lightMat2 = new THREE.MeshBasicMaterial({ color: 0x99e6ff, side: THREE.DoubleSide });
  const lightMat3 = new THREE.MeshBasicMaterial({ color: 0xffa6d8, side: THREE.DoubleSide });

  const p1 = new THREE.Mesh(panelGeo, lightMat1);
  p1.position.set(0, 6, 4);
  p1.lookAt(0, 0, 0);
  envScene.add(p1);

  const p2 = new THREE.Mesh(panelGeo, lightMat2);
  p2.position.set(-7, 2, -3);
  p2.lookAt(0, 0, 0);
  envScene.add(p2);

  const p3 = new THREE.Mesh(panelGeo, lightMat3);
  p3.position.set(7, -1, -2);
  p3.lookAt(0, 0, 0);
  envScene.add(p3);

  const rt = pmrem.fromScene(envScene, 0.04);
  panelGeo.dispose();
  lightMat1.dispose();
  lightMat2.dispose();
  lightMat3.dispose();
  pmrem.dispose();
  return rt;
}

function buildArchetypeMeshes(a, tier) {
  const group = new THREE.Group();

  const primaryMat = trackMat(
    new THREE.MeshPhysicalMaterial({
      color: new THREE.Color(a.palette.primary),
      metalness: 0.72,
      roughness: 0.18,
      clearcoat: 0.9,
      clearcoatRoughness: 0.12,
      envMapIntensity: 1.4,
    })
  );

  const metalMat = trackMat(
    new THREE.MeshPhysicalMaterial({
      color: new THREE.Color(a.palette.metal),
      metalness: 0.88,
      roughness: 0.14,
      clearcoat: 1.0,
      envMapIntensity: 1.5,
    })
  );

  const secondaryMat = trackMat(
    new THREE.MeshPhysicalMaterial({
      color: new THREE.Color(a.palette.secondary),
      metalness: 0.65,
      roughness: 0.25,
      clearcoat: 0.7,
      envMapIntensity: 1.3,
    })
  );

  const emissiveMat = trackMat(
    new THREE.MeshStandardMaterial({
      color: new THREE.Color(a.palette.emissive),
      emissive: new THREE.Color(a.palette.emissive),
      emissiveIntensity: 0.95 * tier.emissiveBoost,
      metalness: 0.25,
      roughness: 0.2,
    })
  );

  const tierRimMat = trackMat(
    new THREE.MeshPhysicalMaterial({
      color: new THREE.Color(tier.rimHex),
      emissive: new THREE.Color(tier.rimHex),
      emissiveIntensity: 0.35 * tier.emissiveBoost,
      metalness: 0.9,
      roughness: 0.15,
      clearcoat: 1.0,
    })
  );

  const baseMat = trackMat(
    new THREE.MeshStandardMaterial({
      color: 0x111936,
      metalness: 0.55,
      roughness: 0.38,
    })
  );

  // Pedestal Base (shared luxury plinth)
  const plinthBottom = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.86, 0.98, 0.24, 8)), baseMat);
  plinthBottom.position.y = -1.26;
  group.add(plinthBottom);

  const plinthRing = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.76, 0.84, 0.12, 16)), tierRimMat);
  plinthRing.position.y = -1.08;
  group.add(plinthRing);

  const plinthTop = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.62, 0.74, 0.14, 8)), metalMat);
  plinthTop.position.y = -0.95;
  group.add(plinthTop);

  // 24 Unique Archetype Centerpieces
  const arch = a.archetype;

  if (arch === 'obelisk') {
    const shaft = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.14, 0.44, 1.55, 4)), primaryMat);
    shaft.position.y = -0.08;
    shaft.rotation.y = Math.PI / 4;
    group.add(shaft);
    const tip = new THREE.Mesh(trackGeo(new THREE.ConeGeometry(0.2, 0.38, 4)), emissiveMat);
    tip.position.y = 0.88;
    tip.rotation.y = Math.PI / 4;
    group.add(tip);
  } else if (arch === 'spray_can') {
    const body = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.42, 0.44, 1.15, 24)), primaryMat);
    body.position.y = -0.25;
    group.add(body);
    const band = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.45, 0.45, 0.34, 24)), secondaryMat);
    band.position.y = -0.25;
    group.add(band);
    const dome = new THREE.Mesh(trackGeo(new THREE.SphereGeometry(0.42, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2)), metalMat);
    dome.position.y = 0.32;
    group.add(dome);
    const cap = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.14, 0.16, 0.24, 16)), emissiveMat);
    cap.position.y = 0.8;
    group.add(cap);
  } else if (arch === 'chalice' || arch === 'goblet' || arch === 'bio_grail') {
    const stem = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.12, 0.22, 0.52, 16)), metalMat);
    stem.position.y = -0.62;
    group.add(stem);
    const cup = new THREE.Mesh(
      trackGeo(new THREE.CylinderGeometry(arch === 'goblet' ? 0.64 : 0.56, 0.22, 0.92, arch === 'bio_grail' ? 8 : 24)),
      primaryMat
    );
    cup.position.y = 0.08;
    group.add(cup);
    const core = new THREE.Mesh(trackGeo(new THREE.OctahedronGeometry(0.26, 0)), emissiveMat);
    core.position.y = 0.68;
    group.add(core);
  } else if (arch === 'crown' || arch === 'volt_crown') {
    const band = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.64, 0.58, 0.42, 12)), primaryMat);
    band.position.y = -0.35;
    group.add(band);
    const spikes = arch === 'volt_crown' ? 6 : 8;
    for (let i = 0; i < spikes; i += 1) {
      const ang = (i / spikes) * Math.PI * 2;
      const spike = new THREE.Mesh(trackGeo(new THREE.ConeGeometry(0.13, 0.65, 4)), i % 2 === 0 ? tierRimMat : emissiveMat);
      spike.position.set(Math.cos(ang) * 0.5, 0.18, Math.sin(ang) * 0.5);
      spike.rotation.z = -Math.cos(ang) * 0.16;
      spike.rotation.x = Math.sin(ang) * 0.16;
      group.add(spike);
    }
    const jewel = new THREE.Mesh(trackGeo(new THREE.OctahedronGeometry(0.24, 0)), emissiveMat);
    jewel.position.y = 0.35;
    group.add(jewel);
  } else if (arch === 'prism' || arch === 'diamond_spire') {
    const h = arch === 'diamond_spire' ? 1.65 : 1.25;
    const r = arch === 'diamond_spire' ? 0.46 : 0.62;
    const upper = new THREE.Mesh(trackGeo(new THREE.ConeGeometry(r, h * 0.62, arch === 'prism' ? 3 : 6)), primaryMat);
    upper.position.y = 0.22;
    group.add(upper);
    const lower = new THREE.Mesh(trackGeo(new THREE.ConeGeometry(r, h * 0.38, arch === 'prism' ? 3 : 6)), secondaryMat);
    lower.rotation.x = Math.PI;
    lower.position.y = -0.45;
    group.add(lower);
    const glow = new THREE.Mesh(trackGeo(new THREE.OctahedronGeometry(0.22, 0)), emissiveMat);
    glow.position.y = 0.92;
    group.add(glow);
  } else if (arch === 'helix') {
    for (let strand = 0; strand < 2; strand += 1) {
      const pts = [];
      const phase = strand * Math.PI;
      for (let i = 0; i <= 24; i += 1) {
        const t = i / 24;
        const angle = t * Math.PI * 3.2 + phase;
        pts.push(new THREE.Vector3(Math.cos(angle) * 0.38, -0.78 + t * 1.65, Math.sin(angle) * 0.38));
      }
      const curve = new THREE.CatmullRomCurve3(pts);
      const tube = new THREE.Mesh(trackGeo(new THREE.TubeGeometry(curve, 36, 0.085, 8, false)), strand === 0 ? primaryMat : secondaryMat);
      group.add(tube);
    }
    const orb = new THREE.Mesh(trackGeo(new THREE.SphereGeometry(0.22, 16, 16)), emissiveMat);
    orb.position.y = 0.95;
    group.add(orb);
  } else if (arch === 'monolith' || arch === 'lime_tower') {
    if (arch === 'lime_tower') {
      for (let tierIdx = 0; tierIdx < 4; tierIdx += 1) {
        const seg = new THREE.Mesh(
          trackGeo(new THREE.CylinderGeometry(0.46 - tierIdx * 0.08, 0.52 - tierIdx * 0.08, 0.36, 6)),
          tierIdx % 2 === 0 ? primaryMat : secondaryMat
        );
        seg.position.y = -0.68 + tierIdx * 0.38;
        seg.rotation.y = tierIdx * 0.35;
        group.add(seg);
      }
      const tip = new THREE.Mesh(trackGeo(new THREE.ConeGeometry(0.14, 0.45, 6)), emissiveMat);
      tip.position.y = 0.9;
      group.add(tip);
    } else {
      const slab = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.68, 1.56, 0.34)), secondaryMat);
      slab.position.y = -0.05;
      group.add(slab);
      const slit = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.14, 1.25, 0.37)), emissiveMat);
      slit.position.y = -0.02;
      group.add(slit);
    }
  } else if (arch === 'torch') {
    const shaft = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.32, 0.14, 1.1, 12)), metalMat);
    shaft.position.y = -0.32;
    group.add(shaft);
    const flameOuter = new THREE.Mesh(trackGeo(new THREE.ConeGeometry(0.42, 0.85, 8)), primaryMat);
    flameOuter.position.y = 0.58;
    group.add(flameOuter);
    const flameCore = new THREE.Mesh(trackGeo(new THREE.ConeGeometry(0.24, 0.65, 8)), emissiveMat);
    flameCore.position.y = 0.68;
    group.add(flameCore);
  } else if (arch === 'synth_pyramid') {
    for (let s = 0; s < 4; s += 1) {
      const step = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.25 + (3 - s) * 0.14, 0.36 + (3 - s) * 0.14, 0.24, 4)), s % 2 === 0 ? secondaryMat : primaryMat);
      step.rotation.y = Math.PI / 4;
      step.position.y = -0.72 + s * 0.24;
      group.add(step);
    }
    const sun = new THREE.Mesh(trackGeo(new THREE.SphereGeometry(0.34, 24, 24)), emissiveMat);
    sun.position.y = 0.56;
    group.add(sun);
  } else if (arch === 'anvil') {
    const waist = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.48, 0.56, 0.42)), secondaryMat);
    waist.position.y = -0.56;
    group.add(waist);
    const top = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(1.18, 0.34, 0.52)), primaryMat);
    top.position.y = -0.14;
    group.add(top);
    const horn = new THREE.Mesh(trackGeo(new THREE.ConeGeometry(0.22, 0.56, 8)), metalMat);
    horn.rotation.z = -Math.PI / 2;
    horn.position.set(0.75, -0.14, 0);
    group.add(horn);
    const crest = new THREE.Mesh(trackGeo(new THREE.OctahedronGeometry(0.25, 0)), emissiveMat);
    crest.position.y = 0.38;
    group.add(crest);
  } else if (arch === 'cryo_wing' || arch === 'iron_crest') {
    const spine = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.16, 0.24, 1.4, 8)), metalMat);
    spine.position.y = -0.12;
    group.add(spine);
    for (const side of [-1, 1]) {
      for (let f = 0; f < 3; f += 1) {
        const wing = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.58 - f * 0.1, 0.16, 0.12)), f === 0 ? primaryMat : secondaryMat);
        wing.position.set(side * (0.42 - f * 0.04), 0.22 - f * 0.24, 0);
        wing.rotation.z = side * (0.42 - f * 0.08);
        group.add(wing);
      }
    }
    const gem = new THREE.Mesh(trackGeo(new THREE.OctahedronGeometry(0.26, 0)), emissiveMat);
    gem.position.y = 0.72;
    group.add(gem);
  } else if (arch === 'solar_orb' || arch === 'permafrost_core') {
    const stem = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.14, 0.24, 0.55, 12)), metalMat);
    stem.position.y = -0.62;
    group.add(stem);
    const orbGeo = arch === 'permafrost_core'
      ? trackGeo(new THREE.IcosahedronGeometry(0.46, 0))
      : trackGeo(new THREE.SphereGeometry(0.44, 24, 24));
    const orb = new THREE.Mesh(orbGeo, primaryMat);
    orb.position.y = 0.12;
    group.add(orb);
    const core = new THREE.Mesh(trackGeo(new THREE.OctahedronGeometry(0.24, 0)), emissiveMat);
    core.position.y = 0.12;
    group.add(core);
  } else if (arch === 'shield') {
    const shieldBody = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.62, 0.16, 1.25, 6)), primaryMat);
    shieldBody.scale.set(1, 1, 0.36);
    shieldBody.position.y = -0.1;
    group.add(shieldBody);
    const emblem = new THREE.Mesh(trackGeo(new THREE.OctahedronGeometry(0.28, 0)), emissiveMat);
    emblem.scale.set(1, 1.3, 0.5);
    emblem.position.set(0, 0.02, 0.22);
    group.add(emblem);
  } else if (arch === 'aurora_pillar') {
    const pillar = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.28, 0.36, 1.48, 7)), primaryMat);
    pillar.position.y = -0.12;
    group.add(pillar);
    const ribbon = new THREE.Mesh(trackGeo(new THREE.TorusGeometry(0.55, 0.06, 12, 36)), emissiveMat);
    ribbon.rotation.x = 1.1;
    ribbon.rotation.y = 0.4;
    ribbon.position.y = 0.05;
    group.add(ribbon);
  } else if (arch === 'mirage_star') {
    const stem = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.12, 0.22, 0.55, 12)), metalMat);
    stem.position.y = -0.62;
    group.add(stem);
    for (let i = 0; i < 5; i += 1) {
      const ang = (i / 5) * Math.PI * 2 - Math.PI / 2;
      const arm = new THREE.Mesh(trackGeo(new THREE.ConeGeometry(0.18, 0.64, 4)), i % 2 === 0 ? primaryMat : tierRimMat);
      arm.position.set(Math.cos(ang) * 0.32, 0.15 + Math.sin(ang) * 0.32, 0);
      arm.rotation.z = ang - Math.PI / 2;
      group.add(arm);
    }
    const center = new THREE.Mesh(trackGeo(new THREE.OctahedronGeometry(0.24, 0)), emissiveMat);
    center.position.y = 0.15;
    group.add(center);
  } else if (arch === 'forged_gear') {
    const stem = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.18, 0.26, 0.52, 12)), baseMat);
    stem.position.y = -0.62;
    group.add(stem);
    const wheel = new THREE.Mesh(trackGeo(new THREE.TorusGeometry(0.46, 0.13, 10, 18)), primaryMat);
    wheel.position.y = 0.16;
    group.add(wheel);
    for (let i = 0; i < 8; i += 1) {
      const ang = (i / 8) * Math.PI * 2;
      const tooth = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.16, 0.2, 0.22)), metalMat);
      tooth.position.set(Math.cos(ang) * 0.58, 0.16 + Math.sin(ang) * 0.58, 0);
      tooth.rotation.z = ang;
      group.add(tooth);
    }
    const hub = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.2, 0.2, 0.28, 12)), emissiveMat);
    hub.rotation.x = Math.PI / 2;
    hub.position.y = 0.16;
    group.add(hub);
  } else if (arch === 'horizon_ring') {
    const ring = new THREE.Mesh(trackGeo(new THREE.TorusGeometry(0.62, 0.11, 16, 40)), primaryMat);
    ring.position.y = 0.08;
    group.add(ring);
    const disc = new THREE.Mesh(trackGeo(new THREE.SphereGeometry(0.32, 24, 24)), emissiveMat);
    disc.position.y = 0.08;
    group.add(disc);
  } else {
    // Fallback sculptural gem
    const gem = new THREE.Mesh(trackGeo(new THREE.OctahedronGeometry(0.55, 0)), primaryMat);
    gem.position.y = 0.05;
    group.add(gem);
  }

  // Twin Sculpted Handles for archetypes with handles
  if (a.orbitStyle.hasHandles && !['cryo_wing', 'iron_crest', 'anvil'].includes(arch)) {
    for (const side of [-1, 1]) {
      const handle = new THREE.Mesh(
        trackGeo(new THREE.TorusGeometry(0.28, 0.055, 10, 20, Math.PI)),
        tierRimMat
      );
      handle.position.set(side * 0.54, 0.08, 0);
      handle.rotation.z = side === -1 ? Math.PI / 2 : -Math.PI / 2;
      group.add(handle);
    }
  }

  // Season-Specific Orbital Rings
  const orbitCount = a.orbitStyle.count || 1;
  for (let i = 0; i < orbitCount; i += 1) {
    const radius = 0.88 + i * 0.14;
    const ringMesh = new THREE.Mesh(
      trackGeo(new THREE.TorusGeometry(radius, 0.028, 10, 48)),
      i === 0 ? tierRimMat : emissiveMat
    );
    ringMesh.position.y = 0.06;
    ringMesh.rotation.x = Math.PI / 2 + (a.orbitStyle.tiltX || 0.3) * (i % 2 === 0 ? 1 : -1);
    ringMesh.rotation.y = (a.orbitStyle.tiltZ || 0.25) * (i + 1);
    ringMesh.userData = { speed: (i % 2 === 0 ? 1 : -1) * (0.45 + i * 0.25) };
    orbitMeshes.push(ringMesh);
    group.add(ringMesh);
  }

  // Tier Sparkle Particles (Champion / Top-2 / Top-3 / Elite)
  const pCount = tier.particleCount || 0;
  for (let i = 0; i < pCount; i += 1) {
    const star = new THREE.Mesh(
      trackGeo(new THREE.OctahedronGeometry(0.055, 0)),
      i % 2 === 0 ? tierRimMat : emissiveMat
    );
    const angle = (i / Math.max(1, pCount)) * Math.PI * 2;
    const rad = 1.02 + (i % 3) * 0.14;
    const yOff = -0.35 + ((i * 0.37) % 1.35);
    star.userData = { angle, rad, yOff, speed: 0.5 + (i % 4) * 0.18 };
    star.position.set(Math.cos(angle) * rad, yOff, Math.sin(angle) * rad);
    particleMeshes.push(star);
    group.add(star);
  }

  return group;
}

function rebuildTrophy() {
  if (!scene) return;
  disposeSceneObjects();
  trophyGroup = buildArchetypeMeshes(asset.value, tierMeta.value);
  trophyGroup.rotation.set(currentRotX, currentRotY, 0);
  scene.add(trophyGroup);
}

function initWebGL() {
  if (!shouldUseWebGL.value || !canvasRef.value || !rootRef.value) return;

  try {
    const width = Math.max(120, rootRef.value.clientWidth || 240);
    const height = Math.max(120, rootRef.value.clientHeight || 240);

    renderer = new THREE.WebGLRenderer({
      canvas: canvasRef.value,
      alpha: true,
      antialias: true,
      powerPreference: 'high-performance',
    });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(width, height, false);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;

    scene = new THREE.Scene();
    envRT = createStudioEnvironment(renderer);
    scene.environment = envRT.texture;

    camera = new THREE.PerspectiveCamera(34, width / height, 0.1, 30);
    camera.position.set(0, 0.12, 5.4);
    camera.lookAt(0, -0.05, 0);

    const hemi = new THREE.HemisphereLight(0xffffff, 0x1e293b, 0.9);
    scene.add(hemi);

    const keyLight = new THREE.DirectionalLight(0xffffff, 1.9);
    keyLight.position.set(3.5, 5.5, 4.5);
    scene.add(keyLight);

    const rimLight = new THREE.PointLight(new THREE.Color(asset.value.palette.emissive), 3.2, 12);
    rimLight.position.set(-2.5, 1.2, -2.5);
    scene.add(rimLight);

    rebuildTrophy();

    if (typeof ResizeObserver !== 'undefined') {
      resizeObserver = new ResizeObserver(() => {
        if (!renderer || !camera || !rootRef.value) return;
        const w = rootRef.value.clientWidth;
        const h = rootRef.value.clientHeight;
        if (w <= 0 || h <= 0) return;
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h, false);
      });
      resizeObserver.observe(rootRef.value);
    }

    if (typeof IntersectionObserver !== 'undefined') {
      intersectionObserver = new IntersectionObserver(
        (entries) => {
          isIntersecting = Boolean(entries[0]?.isIntersecting);
        },
        { threshold: 0.05 }
      );
      intersectionObserver.observe(rootRef.value);
    }

    let lastTime = performance.now();
    const tick = (now) => {
      if (isUnmounted) return;
      rafId = requestAnimationFrame(tick);
      if (!isIntersecting || document.hidden || !renderer || !scene || !camera) return;

      const dt = Math.min(0.05, (now - lastTime) / 1000);
      lastTime = now;

      if (!isDragging) {
        targetRotY += dt * 0.55 + velY;
        targetRotX = Math.max(-0.55, Math.min(0.65, targetRotX + velX));
        velY *= 0.92;
        velX *= 0.92;
      }

      currentRotY += (targetRotY - currentRotY) * 0.14;
      currentRotX += (targetRotX - currentRotX) * 0.14;

      if (trophyGroup) {
        trophyGroup.rotation.y = currentRotY;
        trophyGroup.rotation.x = currentRotX;
        trophyGroup.position.y = Math.sin(now * 0.0018) * 0.05;

        for (const ring of orbitMeshes) {
          ring.rotation.z += dt * (ring.userData.speed || 0.5);
        }
        for (const p of particleMeshes) {
          const a = p.userData.angle + now * 0.001 * p.userData.speed;
          p.position.x = Math.cos(a) * p.userData.rad;
          p.position.z = Math.sin(a) * p.userData.rad;
          p.position.y = p.userData.yOff + Math.sin(now * 0.003 + a) * 0.08;
          p.rotation.y += dt * 2.1;
        }
      }

      renderer.render(scene, camera);
    };

    rafId = requestAnimationFrame(tick);
  } catch {
    webglFailed.value = true;
    cleanupWebGL();
  }
}

function cleanupWebGL() {
  if (rafId !== null) {
    cancelAnimationFrame(rafId);
    rafId = null;
  }
  if (resizeObserver) {
    resizeObserver.disconnect();
    resizeObserver = null;
  }
  if (intersectionObserver) {
    intersectionObserver.disconnect();
    intersectionObserver = null;
  }
  disposeSceneObjects();
  if (envRT) {
    try {
      envRT.dispose();
    } catch {
      // ignore
    }
    envRT = null;
  }
  if (renderer) {
    try {
      renderer.dispose();
    } catch {
      // ignore
    }
    renderer = null;
  }
  scene = null;
  camera = null;
}

function onPointerDown(e) {
  if (!shouldUseWebGL.value || !props.interactive) return;
  isDragging = true;
  lastPointerX = e.clientX;
  lastPointerY = e.clientY;
  velY = 0;
  velX = 0;
  window.addEventListener('pointermove', onPointerMove);
  window.addEventListener('pointerup', onPointerUp);
}

function onPointerMove(e) {
  if (!isDragging) return;
  const dx = e.clientX - lastPointerX;
  const dy = e.clientY - lastPointerY;
  lastPointerX = e.clientX;
  lastPointerY = e.clientY;

  velY = dx * 0.011;
  velX = dy * 0.007;
  targetRotY += velY;
  targetRotX = Math.max(-0.6, Math.min(0.7, targetRotX + velX));
}

function onPointerUp() {
  isDragging = false;
  window.removeEventListener('pointermove', onPointerMove);
  window.removeEventListener('pointerup', onPointerUp);
}

function resetRotation() {
  targetRotX = 0.08;
  velX = 0;
  velY = 0.04;
}

watch(
  () => [props.seasonCode, props.tier],
  () => {
    if (shouldUseWebGL.value && scene) {
      rebuildTrophy();
    }
  }
);

watch(shouldUseWebGL, async (active) => {
  cleanupWebGL();
  if (active) {
    await nextTick();
    initWebGL();
  }
});

onMounted(async () => {
  if (shouldUseWebGL.value) {
    await nextTick();
    initWebGL();
  }
});

onUnmounted(() => {
  isUnmounted = true;
  window.removeEventListener('pointermove', onPointerMove);
  window.removeEventListener('pointerup', onPointerUp);
  cleanupWebGL();
});
</script>
