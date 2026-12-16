<template>
  <section class="mx-auto max-w-7xl px-5 py-10 sm:px-8 sm:py-14 lg:px-10">
    <!-- Zine Editorial Header -->
    <div class="relative overflow-hidden rounded-[28px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[5px_5px_0px_var(--kr-shadow)] sm:p-8">
      <div class="bg-halftone pointer-events-none absolute inset-0 opacity-35" aria-hidden="true" />
      <span
        class="pointer-events-none absolute right-6 top-1/2 z-0 -translate-y-1/2 select-none font-display text-[6rem] font-extrabold leading-none tracking-tighter text-[var(--tier-ink)] opacity-[0.06] dark:opacity-[0.09] sm:right-10 sm:text-[8.5rem]"
        aria-hidden="true"
      >
        {{ t('collections.watermark') }}
      </span>
      <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
      <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />

      <div class="relative z-10 flex flex-wrap items-end justify-between gap-5">
        <div class="min-w-0">
          <div class="flex flex-wrap items-center gap-2">
            <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-[var(--tier-contrast-ink)]">
              {{ t('collections.badge') }}
            </span>
          </div>
          <div class="mt-3 inline-flex max-w-full flex-col items-start">
            <KineticText
              :text="t('collections.title')"
              tag="h1"
              mode="rise"
              class="font-display text-3xl font-extrabold text-[var(--tier-ink)] sm:text-5xl"
            />
            <GraffitiArt
              kind="underline"
              color="var(--tier-accent)"
              class="mt-1.5 h-3.5 w-full max-w-[240px]"
            />
          </div>
          <p class="mt-2.5 max-w-xl text-sm font-medium leading-relaxed text-[var(--tier-muted)] sm:text-base">
            {{ t('collections.subtitle') }}
          </p>
        </div>

        <div v-if="authStore.isAuth.value" class="flex flex-wrap items-center gap-2.5">
          <button
            type="button"
            class="btn-street px-4 py-2.5 text-xs"
            :class="
              showMine
                ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
            "
            @click="toggleMine"
          >
            {{ showMine ? t('collections.filterMine') : t('collections.filterAll') }}
          </button>

          <MagneticWrap :strength="0.18" :max-offset="5">
            <button
              type="button"
              class="btn-street bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
              @click="createOpen = !createOpen"
            >
              <X v-if="createOpen" class="h-4 w-4" />
              <Plus v-else class="h-4 w-4" />
              <span>{{ createOpen ? t('collections.closeForm') : t('collections.createBtn') }}</span>
            </button>
          </MagneticWrap>
        </div>
      </div>
    </div>

    <!-- Create Collection Form -->
    <Transition name="page-fade">
      <form
        v-if="createOpen"
        class="card-poster mt-8 space-y-4 rounded-[26px] p-6 sm:p-7"
        @submit.prevent="createCollection"
      >
        <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
          {{ t('collections.formTitle') }}
        </h2>
        <div class="grid gap-4 sm:grid-cols-2">
          <div>
            <label class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
              {{ t('collections.nameLabel') }}
            </label>
            <input
              v-model.trim="form.title"
              type="text"
              required
              maxlength="140"
              :placeholder="t('collections.namePlaceholder')"
              class="input-street"
            />
          </div>
          <div>
            <label class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
              {{ t('collections.formatLabel') }}
            </label>
            <StreetSelect v-model="form.kind" :options="kindOptions" />
          </div>
        </div>

        <div>
          <label class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
            {{ t('collections.descLabel') }}
          </label>
          <textarea
            v-model.trim="form.description"
            rows="2"
            maxlength="1000"
            :placeholder="t('collections.descPlaceholder')"
            class="input-street min-h-[78px] rounded-[22px] py-2.5"
          />
        </div>

        <div class="flex flex-wrap items-center justify-between gap-3">
          <label class="inline-flex cursor-pointer items-center gap-2.5 text-sm font-bold text-[var(--tier-ink)]">
            <input v-model="form.is_public" type="checkbox" class="checkbox-street" />
            <span>{{ t('collections.isPublicLabel') }}</span>
          </label>
          <button
            type="submit"
            :disabled="submitting"
            class="btn-street bg-[var(--tier-accent)] px-6 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
          >
            {{ submitting ? t('collections.savingBtn') : t('collections.saveBtn') }}
          </button>
        </div>
      </form>
    </Transition>

    <!-- Loading Skeletons -->
    <div v-if="loading" class="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
      <div
        v-for="n in 6"
        :key="n"
        class="h-64 animate-pulse rounded-[26px] border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)]"
      />
    </div>

    <!-- Empty State -->
    <div
      v-else-if="!collections.length"
      class="card-poster bg-halftone relative mt-10 flex flex-col items-center gap-3 p-12 text-center"
    >
      <Layers class="h-10 w-10 text-[var(--kr-crimson)]" />
      <h2 class="font-display text-2xl font-extrabold text-[var(--tier-ink)]">
        {{ t('collections.emptyTitle') }}
      </h2>
      <p class="max-w-md text-sm font-medium text-[var(--tier-muted)]">
        {{ t('collections.emptyDesc') }}
      </p>
      <button
        v-if="authStore.isAuth.value"
        type="button"
        class="btn-street mt-2 bg-[var(--tier-accent)] px-5 py-2.5 text-sm text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
        @click="createOpen = true"
      >
        <Plus class="h-4 w-4" />
        <span>{{ t('collections.createBtn') }}</span>
      </button>
      <div
        class="pointer-events-none mt-4 max-w-full text-[var(--tier-ink)] opacity-50 sm:absolute sm:bottom-4 sm:right-5 sm:mt-0"
        aria-hidden="true"
      >
        <GraffitiArt kind="stencil-stamp" />
      </div>
    </div>

    <!-- Collections Grid -->
    <div v-else class="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
      <ScrollReveal
        v-for="(col, idx) in collections"
        :key="col.id"
        :y="20"
        :delay="Math.min(idx * 0.04, 0.24)"
        class="min-w-0"
      >
        <SpotlightCard
          clip-class="rounded-[26px]"
          class="card-poster group flex h-full min-w-0 flex-col justify-between gap-4 rounded-[26px] p-5"
        >
          <router-link :to="`/collections/${col.id}`" class="flex min-w-0 flex-1 flex-col justify-between gap-4">
            <div class="min-w-0">
              <div class="flex flex-wrap items-center justify-between gap-2">
                <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)]">
                  {{ col.kind === 'tierlist' ? t('collections.kindTierlist') : t('collections.kindList') }}
                </span>
                <span class="inline-flex items-center gap-1.5 font-mono text-xs font-bold text-[var(--tier-muted)]">
                  <span>{{ col.is_public ? t('collections.publicBadge') : t('collections.privateBadge') }}</span>
                  <span>·</span>
                  <span>{{ tp('common.items', col.items_count) }}</span>
                </span>
              </div>

              <h2 class="mt-3 font-display text-xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere] group-hover:text-[var(--kr-crimson)]">
                {{ col.title }}
              </h2>
              <p v-if="col.description" class="mt-1 line-clamp-2 text-xs font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                {{ col.description }}
              </p>

              <!-- 4-Slot Poster Collage or Halftone Tiles -->
              <div class="mt-4 grid grid-cols-4 gap-2">
                <template v-for="slot in 4" :key="slot">
                  <div
                    v-if="col.cover_urls?.[slot - 1]"
                    class="aspect-[3/4] w-full overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] shadow-[2px_2px_0px_var(--kr-shadow)]"
                  >
                    <img
                      :src="resolveMediaUrl(col.cover_urls[slot - 1])"
                      alt=""
                      loading="lazy"
                      class="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
                    />
                  </div>
                  <div
                    v-else
                    class="bg-halftone flex aspect-[3/4] w-full items-center justify-center rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)]"
                    aria-hidden="true"
                  >
                    <span class="font-display text-[9px] font-extrabold text-[var(--tier-muted)]/45">
                      K
                    </span>
                  </div>
                </template>
              </div>
            </div>

            <div class="flex items-center justify-between border-t-2 border-dashed border-[var(--kr-outline)]/25 pt-3 font-mono text-xs font-bold text-[var(--tier-muted)]">
              <span class="truncate">@{{ col.user.username }}</span>
              <span class="inline-flex items-center gap-1 text-[var(--tier-ink)] transition-transform group-hover:translate-x-0.5">
                <span>{{ t('collections.openCard') }}</span>
                <ArrowUpRight class="h-3.5 w-3.5" />
              </span>
            </div>
          </router-link>
        </SpotlightCard>
      </ScrollReveal>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue';
import { ArrowUpRight, Layers, Plus, X } from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { t, tp } from '@/i18n';
import StreetSelect from '@/components/StreetSelect.vue';
import GraffitiArt from '@/components/fx/GraffitiArt.vue';
import KineticText from '@/components/fx/KineticText.vue';
import MagneticWrap from '@/components/fx/MagneticWrap.vue';
import ScrollReveal from '@/components/fx/ScrollReveal.vue';
import SpotlightCard from '@/components/fx/SpotlightCard.vue';

const loading = ref(true);
const showMine = ref(false);
const createOpen = ref(false);
const submitting = ref(false);
const collections = ref([]);

const form = reactive({
  title: '',
  description: '',
  kind: 'list',
  is_public: true,
});

const kindOptions = computed(() => [
  { value: 'list', label: t('collections.formatList') },
  { value: 'tierlist', label: t('collections.formatTierlist') },
]);

async function loadCollections() {
  loading.value = true;
  try {
    const { data } = await api.get('/collections', {
      params: showMine.value ? { mine: true } : {},
    });
    collections.value = data || [];
  } catch {
    collections.value = [];
  } finally {
    loading.value = false;
  }
}

function toggleMine() {
  showMine.value = !showMine.value;
  loadCollections();
}

async function createCollection() {
  submitting.value = true;
  try {
    await api.post('/collections', {
      title: form.title,
      description: form.description || null,
      kind: form.kind,
      is_public: form.is_public,
    });
    toast.success(t('toast.collectionCreated'));
    form.title = '';
    form.description = '';
    createOpen.value = false;
    loadCollections();
  } catch (err) {
    toast.error(extractApiError(err, t('errors.requestFailed')));
  } finally {
    submitting.value = false;
  }
}

onMounted(loadCollections);
</script>
