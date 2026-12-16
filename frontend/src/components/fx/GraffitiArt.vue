<template>
  <!-- 1. Hand-sprayed Crown with Paint Drips -->
  <svg
    v-if="kind === 'crown'"
    viewBox="0 0 120 84"
    fill="none"
    xmlns="http://www.w3.org/2000/svg"
    class="pointer-events-none select-none overflow-visible"
    :style="{ filter: 'drop-shadow(2px 3px 0px rgba(8, 17, 43, 0.6))' }"
    aria-hidden="true"
  >
    <defs />

    <!-- Main expressive matte graffiti crown strokes -->
    <g>
      <path
        d="M15 49 L20 19 C20.5 16.5, 22.5 17, 24 18.5 L42 36 C43.5 37, 45 36.5, 46 34.5 L59 11 C60 9, 62 9, 63 11 L76 34.5 C77 36.5, 78.5 37, 80 35.5 L100 18 C102 16.5, 103.5 17.5, 103.5 20 L105 47"
        :stroke="color"
        stroke-width="5.2"
        stroke-linecap="round"
        stroke-linejoin="round"
      />
      <!-- Irregular double-pass marker texture -->
      <path
        d="M18 47 L21.5 21 L43 37.5 L61 13.5 L78.5 36 L101 20 L104 46"
        :stroke="color"
        stroke-width="2.6"
        stroke-linecap="round"
        stroke-linejoin="round"
        opacity="0.82"
      />
      <!-- Crown base bar -->
      <path
        d="M14 52 C38 56, 76 55, 107 49"
        :stroke="color"
        stroke-width="5.6"
        stroke-linecap="round"
      />
      <path
        d="M19 56 C46 58.5, 74 57.5, 102 53"
        :stroke="color"
        stroke-width="2.4"
        stroke-linecap="round"
        opacity="0.85"
      />

      <!-- Paint drips flowing down -->
      <path
        d="M25 54 C24.5 61, 25.5 67, 25 71"
        :stroke="color"
        stroke-width="3.2"
        stroke-linecap="round"
      />
      <circle cx="25" cy="72.5" r="2.2" :fill="color" />

      <path
        d="M48 56 C47.5 66, 48.8 73, 48 79"
        :stroke="color"
        stroke-width="3.6"
        stroke-linecap="round"
      />
      <circle cx="48" cy="80.5" r="2.6" :fill="color" />

      <path
        d="M77 54.5 C77.5 61, 76.5 65, 77 68"
        :stroke="color"
        stroke-width="2.8"
        stroke-linecap="round"
      />
      <circle cx="77" cy="69.5" r="1.9" :fill="color" />

      <path
        d="M99 51 C99.2 57, 98.5 60.5, 99 63"
        :stroke="color"
        stroke-width="2.6"
        stroke-linecap="round"
      />
      <circle cx="99" cy="64.5" r="1.8" :fill="color" />

      <!-- Spray splatter specks -->
      <circle cx="11" cy="24" r="1.8" :fill="color" opacity="0.85" />
      <circle cx="55" cy="5" r="1.5" :fill="color" opacity="0.8" />
      <circle cx="109" cy="14" r="2" :fill="color" opacity="0.85" />
      <circle cx="113" cy="29" r="1.3" :fill="color" opacity="0.7" />
    </g>
  </svg>

  <!-- 2. Curved Hand-Drawn Spray Arrow with Drip & Optional Tag -->
  <div
    v-else-if="kind === 'arrow'"
    class="pointer-events-none select-none"
    aria-hidden="true"
  >
    <div class="relative inline-flex w-full flex-col items-start">
      <span
        v-if="tag"
        class="-mb-1.5 ml-1 inline-block font-mono text-[10px] font-bold uppercase tracking-[0.16em] text-white/85"
      >
        {{ tag }}
      </span>
      <svg
        viewBox="0 0 164 84"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        class="h-auto w-full overflow-visible"
        :style="{ filter: 'drop-shadow(2px 3px 0px rgba(8, 17, 43, 0.58))' }"
      >
        <g>
          <!-- Curved sweeping shaft -->
          <path
            d="M10 56 C38 64, 88 58, 142 35"
            :stroke="color"
            stroke-width="4.6"
            stroke-linecap="round"
          />
          <path
            d="M14 58 C44 65, 92 59, 138 37"
            :stroke="color"
            stroke-width="2.2"
            stroke-linecap="round"
            opacity="0.78"
          />
          <!-- Hand-drawn arrowhead -->
          <path
            d="M119 23 C129 28, 138 32, 147 34 C139 42, 132 49, 125 55"
            :stroke="color"
            stroke-width="4.6"
            stroke-linecap="round"
            stroke-linejoin="round"
          />
          <path
            d="M123 26 L144 34.5 L128 51"
            :stroke="color"
            stroke-width="2.3"
            stroke-linecap="round"
            stroke-linejoin="round"
            opacity="0.82"
          />
          <!-- Tip paint drip -->
          <path
            d="M147 36 C147.8 46, 146.5 54, 147.2 61"
            :stroke="color"
            stroke-width="2.8"
            stroke-linecap="round"
          />
          <circle cx="147.2" cy="63" r="2.2" :fill="color" />
          <!-- Overspray specks -->
          <circle cx="155" cy="28" r="1.7" :fill="color" opacity="0.85" />
          <circle cx="157" cy="40" r="1.2" :fill="color" opacity="0.75" />
          <circle cx="72" cy="67" r="1.4" :fill="color" opacity="0.7" />
        </g>
      </svg>
    </div>
  </div>

  <!-- 3. Hand-Drawn 5-Point Spray Star with Small Paint Drip -->
  <svg
    v-else-if="kind === 'star'"
    viewBox="0 0 48 54"
    fill="none"
    xmlns="http://www.w3.org/2000/svg"
    class="pointer-events-none select-none overflow-visible"
    :style="{ filter: 'drop-shadow(1.5px 2px 0px rgba(8, 17, 43, 0.55))' }"
    aria-hidden="true"
  >
    <g>
      <!-- Slightly organic hand-drawn 5-point star -->
      <path
        d="M24 5 L29.2 17.6 L42.8 18.4 L32.2 26.8 L35.8 40 L24.2 32.2 L12.8 40.4 L16.2 27.1 L5.4 18.8 L19 17.8 Z"
        :fill="color"
        :stroke="color"
        stroke-width="1.8"
        stroke-linejoin="round"
      />
      <!-- Small drip from bottom-right star tip -->
      <path
        d="M35.5 39.5 C36 44, 35 47.5, 35.5 50"
        :stroke="color"
        stroke-width="2.1"
        stroke-linecap="round"
      />
      <circle cx="35.5" cy="51.2" r="1.5" :fill="color" />
      <!-- Tiny spray dot -->
      <circle cx="43" cy="11" r="1.2" :fill="color" opacity="0.82" />
    </g>
  </svg>

  <!-- 4. Dynamic Double Spray/Marker Underline -->
  <div
    v-else-if="kind === 'underline'"
    class="pointer-events-none select-none"
    aria-hidden="true"
  >
    <svg
      viewBox="0 0 240 22"
      preserveAspectRatio="none"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      class="block h-full w-full overflow-visible"
    >
      <g>
        <path
          d="M3 10 Q 68 3, 134 8 T 236 6"
          :stroke="color"
          stroke-width="4.2"
          stroke-linecap="round"
        />
        <path
          d="M16 16.5 Q 108 11.5, 214 15.5"
          :stroke="color"
          stroke-width="2.4"
          stroke-linecap="round"
          opacity="0.82"
        />
        <circle cx="228" cy="14" r="1.6" :fill="color" opacity="0.8" />
      </g>
    </svg>
  </div>

  <!-- 5. Round White Die-Cut Peel Sticker with Curled Top-Right Corner -->
  <div
    v-else-if="kind === 'peel-sticker'"
    class="pointer-events-none select-none"
    aria-hidden="true"
  >
    <div
      class="relative flex h-[96px] w-[96px] items-center justify-center rounded-full sm:h-[104px] sm:w-[104px]"
      :style="{ filter: 'drop-shadow(4px 6px 0px rgba(8, 17, 43, 0.78))' }"
    >
      <svg
        viewBox="0 0 104 104"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        class="absolute inset-0 h-full w-full overflow-visible"
      >
        <defs>
          <clipPath :id="clipId">
            <path d="M 60 3.66 L 100.34 44 A 49 49 0 1 1 60 3.66 Z" />
          </clipPath>
          <filter :id="glowId" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="2.1" />
          </filter>
          <linearGradient :id="gradId" x1="88" y1="16" x2="68" y2="36" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stop-color="#D4DDF2" />
            <stop offset="52%" stop-color="#FFFFFF" />
            <stop offset="100%" stop-color="#BECBE6" />
          </linearGradient>
        </defs>

        <!-- Main white sticker body with top-right peeled back -->
        <path
          d="M 60 3.66 L 100.34 44 A 49 49 0 1 1 60 3.66 Z"
          fill="#FFFFFF"
        />

        <!-- Subtle dashed inner print ring -->
        <circle
          cx="52"
          cy="52"
          r="43"
          stroke="#0B1536"
          stroke-opacity="0.16"
          stroke-width="1.2"
          stroke-dasharray="3 3"
          :clip-path="`url(#${clipId})`"
        />

        <!-- Soft shadow cast under the peeled corner onto the sticker face -->
        <path
          d="M 60 3.66 L 100.34 44 A 49 49 0 0 1 60 3.66 Z"
          transform="translate(-3, 4)"
          fill="#0B1536"
          fill-opacity="0.28"
          :filter="`url(#${glowId})`"
          :clip-path="`url(#${clipId})`"
        />

        <!-- Crisp outer ink border around unpeeled body -->
        <path
          d="M 60 3.66 L 100.34 44 A 49 49 0 1 1 60 3.66 Z"
          stroke="#0B1536"
          stroke-width="2.2"
          stroke-linejoin="round"
        />

        <!-- Curled top-right corner flap -->
        <path
          d="M 60 3.66 L 100.34 44 A 49 49 0 0 1 60 3.66 Z"
          :fill="`url(#${gradId})`"
          stroke="#0B1536"
          stroke-width="2"
          stroke-linejoin="round"
        />
      </svg>

      <!-- Centered Sticker Typography -->
      <div class="relative z-10 flex flex-col items-center justify-center px-3.5 pr-4 pt-2.5 text-center leading-none">
        <span class="font-mono text-[9px] font-bold uppercase tracking-[0.1em] text-[#0B1536]">
          {{ label || 'KOCKERS' }}
        </span>
        <span class="my-1 inline-flex items-center gap-0.5 rounded-full border border-[#0B1536] bg-[#32E05B] px-2 py-0.5 font-mono text-[8px] font-extrabold uppercase tracking-wide text-[#0B1536]">
          {{ tag || '★ 25.0 ★' }}
        </span>
        <span class="font-mono text-[8px] font-bold uppercase tracking-[0.12em] text-[#33457A]">
          {{ sublabel || 'RAW SCORE' }}
        </span>
      </div>
    </div>
  </div>

  <!-- 6. Torn Masking Tape Strip with Printed Mono Text -->
  <div
    v-else-if="kind === 'tape-strip'"
    class="pointer-events-none select-none"
    aria-hidden="true"
  >
    <div
      class="inline-block"
      :style="{ filter: 'drop-shadow(2px 3px 4px rgba(8, 17, 43, 0.34))' }"
    >
      <div
        class="px-4 py-1.5 text-center"
        :style="{
          clipPath:
            'polygon(3% 0%, 97% 0%, 100% 15%, 96% 34%, 100% 54%, 97% 75%, 100% 92%, 97% 100%, 3% 100%, 0% 84%, 4% 63%, 0% 41%, 3% 21%)',
          backgroundColor: 'rgba(246, 238, 206, 0.91)',
          backgroundImage:
            'repeating-linear-gradient(90deg, rgba(11, 21, 54, 0.04) 0px, rgba(11, 21, 54, 0.04) 1px, transparent 1px, transparent 6px), linear-gradient(180deg, rgba(255, 255, 255, 0.42) 0%, rgba(255, 255, 255, 0) 28%, rgba(11, 21, 54, 0.09) 100%)',
        }"
      >
        <p class="font-mono text-[10px] font-extrabold uppercase leading-tight tracking-wider text-[#0B1536]">
          {{ label || '7 CRITERIA //' }}
        </p>
        <p
          v-if="sublabel"
          class="font-mono text-[9.5px] font-bold uppercase leading-tight tracking-[0.14em] text-[#0B1536]/80"
        >
          {{ sublabel }}
        </p>
      </div>
    </div>
  </div>

  <!-- 7. Chunky Street-Piece Graffiti "RATE" Wordmark (Throw-Up Style with 3D Block Shadow, Drips & Gloss) -->
  <svg
    v-else-if="kind === 'rate-tag'"
    viewBox="0 0 524 232"
    fill="none"
    xmlns="http://www.w3.org/2000/svg"
    class="pointer-events-none select-none overflow-visible"
    aria-hidden="true"
  >
    <defs>
      <linearGradient :id="rateGradId" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="#FF7EB3" />
        <stop offset="48%" :stop-color="color" />
        <stop offset="100%" stop-color="#D81B68" />
      </linearGradient>
      <linearGradient :id="rateDripGradId" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="#D81B68" />
        <stop offset="100%" :stop-color="color" />
      </linearGradient>
    </defs>

    <!-- 1. Solid 3D Extruded Block Shadow (two stepped passes for real street-piece depth) -->
    <g transform="translate(11, 13)" fill="#08112B" stroke="#08112B" stroke-width="14" stroke-linejoin="round" stroke-linecap="round">
      <!-- R shadow -->
      <path fill-rule="evenodd" d="M24 38 C52 24, 118 18, 146 44 C162 60, 158 96, 122 114 L156 174 L108 188 L78 134 L76 188 L20 190 C18 136, 18 84, 24 38 Z M68 62 L68 96 C94 96, 108 88, 108 76 C108 64, 92 60, 68 62 Z" />
      <!-- A shadow -->
      <path fill-rule="evenodd" d="M196 18 L244 16 L284 182 L234 186 L224 152 L182 154 L170 188 L122 186 L196 18 Z M212 72 L196 116 L220 115 Z" />
      <!-- T shadow -->
      <path d="M256 32 C304 24, 352 18, 398 18 L392 68 L352 72 L360 182 L302 188 L298 76 L260 82 Z" />
      <!-- E shadow -->
      <path d="M380 30 L498 20 L492 68 L434 72 L434 90 L484 86 L480 124 L434 128 L434 144 L504 136 L496 182 L380 190 C376 138, 376 84, 380 30 Z" />
    </g>
    <g transform="translate(5.5, 6.5)" fill="#08112B" stroke="#08112B" stroke-width="13" stroke-linejoin="round" stroke-linecap="round">
      <path fill-rule="evenodd" d="M24 38 C52 24, 118 18, 146 44 C162 60, 158 96, 122 114 L156 174 L108 188 L78 134 L76 188 L20 190 C18 136, 18 84, 24 38 Z M68 62 L68 96 C94 96, 108 88, 108 76 C108 64, 92 60, 68 62 Z" />
      <path fill-rule="evenodd" d="M196 18 L244 16 L284 182 L234 186 L224 152 L182 154 L170 188 L122 186 L196 18 Z M212 72 L196 116 L220 115 Z" />
      <path d="M256 32 C304 24, 352 18, 398 18 L392 68 L352 72 L360 182 L302 188 L298 76 L260 82 Z" />
      <path d="M380 30 L498 20 L492 68 L434 72 L434 90 L484 86 L480 124 L434 128 L434 144 L504 136 L496 182 L380 190 C376 138, 376 84, 380 30 Z" />
    </g>

    <!-- 2. Chunky Outlined Paint Drips Oozing Down -->
    <g stroke="#08112B" stroke-width="5.5" stroke-linejoin="round" stroke-linecap="round">
      <!-- R left stem drip -->
      <path d="M38 180 L38 206 C38 214, 52 214, 52 206 L52 180 Z" :fill="`url(#${rateDripGradId})`" />
      <!-- A left foot drip -->
      <path d="M142 178 L142 198 C142 205, 154 205, 154 198 L154 178 Z" :fill="`url(#${rateDripGradId})`" />
      <!-- T long center drip -->
      <path d="M322 178 L322 214 C322 223, 338 223, 338 214 L338 178 Z" :fill="`url(#${rateDripGradId})`" />
      <!-- T right top-bar drip -->
      <path d="M374 62 L374 88 C374 95, 386 95, 386 88 L386 60 Z" :fill="`url(#${rateDripGradId})`" />
      <!-- E bottom-right drip -->
      <path d="M468 170 L468 196 C468 204, 482 204, 482 196 L482 170 Z" :fill="`url(#${rateDripGradId})`" />
      <!-- Detached falling paint drops -->
      <circle cx="330" cy="226" r="4" :fill="color" stroke="#08112B" stroke-width="3" />
      <circle cx="45" cy="221" r="3.2" :fill="color" stroke="#08112B" stroke-width="2.5" />
    </g>

    <!-- 3. Main Fat Overlapping Graffiti Letters -->
    <g stroke="#08112B" stroke-width="7.5" stroke-linejoin="round" stroke-linecap="round">
      <!-- E (rightmost) -->
      <path
        d="M380 30 L498 20 L492 68 L434 72 L434 90 L484 86 L480 124 L434 128 L434 144 L504 136 L496 182 L380 190 C376 138, 376 84, 380 30 Z"
        :fill="`url(#${rateGradId})`"
      />
      <!-- T (overlaps E edge slightly) -->
      <path
        d="M256 32 C304 24, 352 18, 398 18 L392 68 L352 72 L360 182 L302 188 L298 76 L260 82 Z"
        :fill="`url(#${rateGradId})`"
      />
      <!-- A (tall center anchor) -->
      <path
        fill-rule="evenodd"
        d="M196 18 L244 16 L284 182 L234 186 L224 152 L182 154 L170 188 L122 186 L196 18 Z M212 72 L196 116 L220 115 Z"
        :fill="`url(#${rateGradId})`"
      />
      <!-- R (bold front left) -->
      <path
        fill-rule="evenodd"
        d="M24 38 C52 24, 118 18, 146 44 C162 60, 158 96, 122 114 L156 174 L108 188 L78 134 L76 188 L20 190 C18 136, 18 84, 24 38 Z M68 62 L68 96 C94 96, 108 88, 108 76 C108 64, 92 60, 68 62 Z"
        :fill="`url(#${rateGradId})`"
      />
    </g>

    <!-- 4. Glossy White Graffiti Shine Streaks & Highlights -->
    <g stroke="#FFFFFF" stroke-linecap="round" stroke-linejoin="round" opacity="0.92">
      <!-- R highlight -->
      <path d="M35 50 C34 82, 33 116, 34 148" stroke-width="5" />
      <path d="M56 38 C86 32, 116 34, 132 48" stroke-width="4.5" />
      <circle cx="34" cy="166" r="2.8" fill="#FFFFFF" stroke="none" />
      <!-- A highlight -->
      <path d="M148 158 L199 36" stroke-width="5" />
      <path d="M206 32 L228 31" stroke-width="4" />
      <circle cx="141" cy="172" r="2.6" fill="#FFFFFF" stroke="none" />
      <!-- T highlight -->
      <path d="M272 44 C308 38, 346 34, 380 33" stroke-width="5" />
      <path d="M314 82 L316 146" stroke-width="4.5" />
      <circle cx="317" cy="162" r="2.6" fill="#FFFFFF" stroke="none" />
      <!-- E highlight -->
      <path d="M394 44 L478 36" stroke-width="4.8" />
      <path d="M393 64 C391 96, 391 128, 393 158" stroke-width="4.5" />
      <path d="M442 153 L488 148" stroke-width="3.6" opacity="0.75" />
    </g>

    <!-- 5. Street Spray Splatters & Overspray Specks -->
    <g>
      <circle cx="8" cy="64" r="4.5" :fill="color" stroke="#08112B" stroke-width="2" />
      <circle cx="15" cy="44" r="2.5" :fill="color" opacity="0.88" />
      <circle cx="164" cy="24" r="3.6" fill="#32E05B" stroke="#08112B" stroke-width="1.8" />
      <circle cx="268" cy="12" r="3" :fill="color" opacity="0.9" />
      <circle cx="512" cy="34" r="4.6" :fill="color" stroke="#08112B" stroke-width="2" />
      <circle cx="517" cy="56" r="2.8" fill="#32E05B" opacity="0.9" />
      <circle cx="506" cy="112" r="3.2" :fill="color" opacity="0.85" />
      <circle cx="94" cy="204" r="3" :fill="color" opacity="0.85" />
      <circle cx="272" cy="202" r="3.4" fill="#32E05B" stroke="#08112B" stroke-width="1.6" />
    </g>
  </svg>

  <!-- 8. Zine Stencil Stamp with Mini Barcode & Serial -->
  <div
    v-else
    class="pointer-events-none select-none"
    aria-hidden="true"
  >
    <div class="inline-flex max-w-full items-center gap-2.5 border-y border-current/45 px-1 py-1">
      <svg
        viewBox="0 0 38 22"
        class="h-5 w-9 shrink-0"
        fill="currentColor"
        xmlns="http://www.w3.org/2000/svg"
      >
        <rect x="0" y="1" width="1.5" height="20" />
        <rect x="3" y="1" width="2.8" height="20" />
        <rect x="7.5" y="1" width="1.2" height="20" />
        <rect x="10.5" y="1" width="1.8" height="20" />
        <rect x="14" y="1" width="3.2" height="20" />
        <rect x="19" y="1" width="1.2" height="20" />
        <rect x="22" y="1" width="2.2" height="20" />
        <rect x="26" y="1" width="1.2" height="20" />
        <rect x="29" y="1" width="2.8" height="20" />
        <rect x="33.5" y="1" width="1.2" height="20" />
        <rect x="36" y="1" width="2" height="20" />
      </svg>
      <div class="min-w-0 font-mono text-[9px] font-bold uppercase leading-tight tracking-[0.14em]">
        <p class="truncate">{{ label || 'KOCKERS // NO ALGO' }}</p>
        <p class="mt-0.5 truncate opacity-80">{{ sublabel || '7 CRITERIA // 25.0 MAX' }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useId } from 'vue';

defineProps({
  kind: {
    type: String,
    required: true,
    validator: (v) =>
      ['crown', 'arrow', 'star', 'underline', 'peel-sticker', 'tape-strip', 'rate-tag', 'stencil-stamp'].includes(v),
  },
  label: {
    type: String,
    default: '',
  },
  sublabel: {
    type: String,
    default: '',
  },
  tag: {
    type: String,
    default: '',
  },
  color: {
    type: String,
    default: '#32E05B',
  },
});

const uid = useId();
const glowId = `ga-glow-${uid}`;
const clipId = `ga-clip-${uid}`;
const gradId = `ga-grad-${uid}`;
const rateGradId = `ga-rate-grad-${uid}`;
const rateDripGradId = `ga-rate-drip-${uid}`;
</script>
