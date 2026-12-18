<template>
  <section class="mx-auto max-w-7xl px-5 py-10 sm:px-8 sm:py-14 lg:px-10">
    <!-- Zine Editorial Header -->
    <div class="relative mb-8 overflow-hidden rounded-[28px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[5px_5px_0px_var(--kr-shadow)] sm:p-8">
      <div class="bg-halftone pointer-events-none absolute inset-0 opacity-35" aria-hidden="true" />
      <span
        class="pointer-events-none absolute right-6 top-1/2 z-0 -translate-y-1/2 select-none font-display text-[5.5rem] font-extrabold leading-none tracking-tighter text-[var(--tier-ink)] opacity-[0.06] dark:opacity-[0.09] sm:right-10 sm:text-[8.5rem]"
        aria-hidden="true"
      >
        {{ t('moderation.watermark') }}
      </span>
      <div class="poster-crop-mark left-3 top-3 z-10" aria-hidden="true" />
      <div class="poster-crop-mark bottom-3 right-3 z-10" aria-hidden="true" />

      <div class="relative z-10 flex flex-wrap items-end justify-between gap-5">
        <div class="min-w-0">
          <div class="flex flex-wrap items-center gap-2">
            <span class="sticker-diecut-sm inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--kr-crimson)] px-3 py-0.5 font-mono text-xs font-bold uppercase tracking-widest text-white">
              {{ t('moderation.badge') }}
            </span>
          </div>
          <div class="mt-3 inline-flex max-w-full flex-col items-start">
            <KineticText
              :text="t('moderation.title')"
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
            {{ t('moderation.subtitle') }}
          </p>
        </div>

        <div class="flex flex-wrap gap-2">
          <button
            v-for="tab in tabs"
            :key="tab.id"
            type="button"
            class="btn-street px-4 py-2 text-xs"
            :class="
              activeTab === tab.id
                ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]'
                : 'bg-[var(--kr-surface)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
            "
            @click="switchTab(tab.id)"
          >
            <span>{{ tab.label }}</span>
            <span
              v-if="tab.badge !== undefined"
              class="rounded-full border border-[var(--kr-outline)] px-2 py-0.5 font-mono text-[10px] font-extrabold tabular-nums"
              :class="
                tab.badge > 0
                  ? 'bg-[var(--kr-crimson)] text-white'
                  : activeTab === tab.id
                    ? 'bg-black/15 text-current'
                    : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)]'
              "
            >
              {{ tab.badge }}
            </span>
          </button>
        </div>
      </div>
    </div>

    <!-- TAB 0.5: EDIT REQUESTS -->
    <div v-if="activeTab === 'edit_requests'" class="card-poster space-y-5 rounded-[26px] p-6">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div class="min-w-0">
          <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
            {{ t('moderation.editRequests.title') }}
          </h2>
        </div>

        <div class="flex flex-wrap items-center gap-2">
          <button
            v-for="f in editRequestFilters"
            :key="f.value"
            type="button"
            class="cursor-pointer rounded-full border-2 border-[var(--kr-outline)] px-4 py-1.5 font-mono text-xs font-bold uppercase transition-all"
            :class="
              editRequestFilter === f.value
                ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
            "
            @click="setEditRequestFilter(f.value)"
          >
            {{ f.label }}
          </button>
        </div>
      </div>

      <div v-if="loadingEditRequests" class="space-y-3">
        <div
          v-for="n in 3"
          :key="n"
          class="h-40 animate-pulse rounded-[24px] border-2 border-[var(--kr-outline)]/20 bg-[var(--kr-surface-soft)]"
        />
      </div>

      <p
        v-else-if="!editRequests.length"
        class="rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] p-6 text-center text-sm font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]"
      >
        {{ emptyEditRequestsText }}
      </p>

      <div v-else class="space-y-4">
        <article
          v-for="req in editRequests"
          :key="req.id"
          class="card-poster space-y-4 rounded-[24px] bg-[var(--kr-surface-soft)] p-5"
        >
          <div class="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div class="min-w-0 flex-1 space-y-1.5">
              <div class="flex flex-wrap items-center gap-2">
                <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-ink)]">
                  {{ entityTypeLabel(req.entity_type) }}
                </span>
                <span
                  class="rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase"
                  :class="approvalBadgeClass(req.status)"
                >
                  {{ editRequestStatusLabel(req.status) }}
                </span>
              </div>

              <p
                v-if="req.current_name || req.proposed_name"
                class="font-display text-base font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]"
              >
                {{ req.current_name || req.proposed_name }}
              </p>

              <div class="flex flex-wrap items-center gap-2 font-mono text-xs font-bold text-[var(--tier-muted)]">
                <router-link
                  v-if="req.requester_username"
                  :to="`/u/${safePathSegment(req.requester_username)}`"
                  class="font-display text-sm font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere] hover:underline"
                >
                  @{{ req.requester_username }}
                </router-link>
                <span v-else class="font-display text-sm font-extrabold text-[var(--tier-ink)]">
                  {{ t('common.anonymous') }}
                </span>
                <span v-if="req.created_at" class="[overflow-wrap:anywhere]">
                  · {{ t('moderation.submittedAt', { date: formatDateTime(req.created_at) }) }}
                </span>
              </div>
            </div>

            <div v-if="req.status === 'pending'" class="flex shrink-0 flex-wrap items-center gap-2">
              <button
                type="button"
                :disabled="processingEditRequestId === req.id"
                class="btn-street bg-[var(--tier-accent)] px-4 py-2 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                @click="approveEditRequest(req)"
              >
                <Check class="h-3.5 w-3.5 shrink-0" />
                <span>{{ processingEditRequestId === req.id ? t('moderation.approvingBtn') : t('moderation.actionApprove') }}</span>
              </button>

              <button
                type="button"
                :disabled="processingEditRequestId === req.id"
                class="btn-street bg-[var(--kr-crimson)] px-4 py-2 text-xs text-white"
                @click="openEditRejectModal(req)"
              >
                <X class="h-3.5 w-3.5 shrink-0" />
                <span>{{ t('moderation.actionReject') }}</span>
              </button>
            </div>
          </div>

          <!-- Was -> Now comparison -->
          <div class="space-y-3">
            <div
              v-if="isNameChanged(req)"
              class="rounded-[20px] border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] p-4"
            >
              <p class="mb-2.5 font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                {{ t('moderation.editRequests.nameField') }}
              </p>
              <div class="grid gap-3 md:grid-cols-2">
                <div class="min-w-0 rounded-[20px] border-2 border-[var(--kr-outline)]/25 bg-[var(--kr-surface-soft)] p-3.5">
                  <span class="inline-block rounded-full border border-[var(--kr-outline)]/35 bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                    {{ t('moderation.editRequests.beforeLabel') }}
                  </span>
                  <p class="mt-2 font-display text-sm font-bold text-[var(--tier-muted)] line-through decoration-2 [overflow-wrap:anywhere]">
                    {{ req.current_name || '—' }}
                  </p>
                </div>
                <div class="min-w-0 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] p-3.5">
                  <span class="inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-contrast-ink)]">
                    {{ t('moderation.editRequests.afterLabel') }}
                  </span>
                  <p class="mt-2 font-display text-sm font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                    {{ req.proposed_name }}
                  </p>
                </div>
              </div>
            </div>

            <div
              v-else-if="!isDescChanged(req) && !isPhotoProposed(req)"
              class="rounded-[20px] border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] p-4"
            >
              <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                {{ t('moderation.editRequests.nameField') }}
              </p>
              <p class="mt-1.5 font-display text-sm font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                {{ req.proposed_name || req.current_name || '—' }}
              </p>
            </div>

            <div
              v-if="isDescChanged(req)"
              class="rounded-[20px] border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] p-4"
            >
              <p class="mb-2.5 font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                {{ t('moderation.editRequests.descriptionField') }}
              </p>
              <div class="grid gap-3 md:grid-cols-2">
                <div class="min-w-0 rounded-[20px] border-2 border-[var(--kr-outline)]/25 bg-[var(--kr-surface-soft)] p-3.5">
                  <span class="inline-block rounded-full border border-[var(--kr-outline)]/35 bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                    {{ t('moderation.editRequests.beforeLabel') }}
                  </span>
                  <p class="mt-2 whitespace-pre-wrap text-sm font-medium leading-relaxed text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                    {{ req.current_description || '—' }}
                  </p>
                </div>
                <div class="min-w-0 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] p-3.5">
                  <span class="inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-contrast-ink)]">
                    {{ t('moderation.editRequests.afterLabel') }}
                  </span>
                  <p class="mt-2 whitespace-pre-wrap text-sm font-medium leading-relaxed text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                    {{ req.proposed_description }}
                  </p>
                </div>
              </div>
            </div>

            <div
              v-if="isPhotoProposed(req)"
              class="rounded-[20px] border-2 border-[var(--kr-outline)]/30 bg-[var(--kr-surface)] p-4"
            >
              <p class="mb-2.5 font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
                {{ t('moderation.editRequests.coverField') }}
              </p>
              <div class="flex flex-wrap items-center gap-4">
                <div v-if="req.current_thumbnail_url" class="min-w-0 space-y-1.5">
                  <span class="inline-block rounded-full border border-[var(--kr-outline)]/35 bg-[var(--kr-surface-soft)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                    {{ t('moderation.editRequests.beforeLabel') }}
                  </span>
                  <div class="h-32 w-24 overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)]/50 bg-[var(--kr-surface-soft)]">
                    <img
                      :src="resolveMediaUrl(req.current_thumbnail_url)"
                      :alt="t('moderation.editRequests.beforeLabel')"
                      class="h-full w-full object-cover"
                    />
                  </div>
                </div>

                <ArrowRight
                  v-if="req.current_thumbnail_url"
                  class="hidden h-5 w-5 shrink-0 text-[var(--tier-muted)] sm:block"
                />

                <div class="min-w-0 space-y-1.5">
                  <span class="inline-block rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-contrast-ink)]">
                    {{ t('moderation.editRequests.afterLabel') }}
                  </span>
                  <div class="h-32 w-24 overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] shadow-[3px_3px_0px_var(--kr-shadow)]">
                    <img
                      :src="resolveMediaUrl(req.proposed_thumbnail_url || req.proposed_photo_url)"
                      :alt="t('moderation.editRequests.afterLabel')"
                      class="h-full w-full object-cover"
                    />
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Requester Reason -->
          <div class="min-w-0 rounded-[20px] border-2 border-[var(--kr-outline)]/25 bg-[var(--kr-surface)] p-4">
            <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
              {{ t('moderation.editRequests.reasonLabel') }}
            </p>
            <p class="mt-1.5 whitespace-pre-wrap text-sm font-medium leading-relaxed text-[var(--tier-ink)] [overflow-wrap:anywhere]">
              {{ req.reason || t('moderation.noReasonProvided') }}
            </p>
          </div>

          <!-- Rejection Comment -->
          <div
            v-if="req.status === 'rejected' && req.review_comment"
            class="min-w-0 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] p-4"
          >
            <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--kr-crimson-ink)]">
              {{ t('moderation.editRequests.reviewCommentLabel') }}
            </p>
            <p class="mt-1.5 whitespace-pre-wrap text-sm font-medium leading-relaxed text-[var(--tier-ink)] [overflow-wrap:anywhere]">
              {{ req.review_comment }}
            </p>
          </div>
        </article>
      </div>
    </div>

    <!-- TAB 0: REGISTRATIONS -->
    <div v-if="activeTab === 'registrations'" class="card-poster space-y-5 rounded-[26px] p-6">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div class="min-w-0">
          <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
            {{ t('moderation.registrationsTitle') }}
          </h2>
        </div>

        <div class="flex flex-wrap items-center gap-2">
          <button
            v-for="f in registrationFilters"
            :key="f.value"
            type="button"
            class="cursor-pointer rounded-full border-2 border-[var(--kr-outline)] px-4 py-1.5 font-mono text-xs font-bold uppercase transition-all"
            :class="
              registrationFilter === f.value
                ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] shadow-[2px_2px_0px_var(--kr-shadow)]'
                : 'bg-[var(--kr-surface-soft)] text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]'
            "
            @click="setRegistrationFilter(f.value)"
          >
            {{ f.label }}
          </button>
        </div>
      </div>

      <div
        v-if="registrationStatusMsg"
        class="flex flex-wrap items-center justify-between gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--tier-accent-soft)] px-4 py-3 text-xs font-bold text-[var(--tier-ink)]"
      >
        <span class="min-w-0 flex-1 [overflow-wrap:anywhere]">{{ registrationStatusMsg }}</span>
        <button
          type="button"
          class="btn-street h-7 w-7 shrink-0 bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)]"
          :aria-label="t('common.close')"
          @click="registrationStatusMsg = ''"
        >
          <X class="h-3.5 w-3.5" />
        </button>
      </div>

      <div v-if="loadingRegistrations" class="space-y-3">
        <div
          v-for="n in 3"
          :key="n"
          class="h-32 animate-pulse rounded-[22px] border-2 border-[var(--kr-outline)]/20 bg-[var(--kr-surface-soft)]"
        />
      </div>

      <p
        v-else-if="!registrations.length"
        class="rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] p-6 text-center text-sm font-medium text-[var(--tier-muted)]"
      >
        {{ emptyRegistrationsText }}
      </p>

      <div v-else class="space-y-4">
        <article
          v-for="reg in registrations"
          :key="reg.id"
          class="space-y-3.5 rounded-[22px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-5"
        >
          <div class="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div class="min-w-0 space-y-1">
              <div class="flex flex-wrap items-center gap-2">
                <span class="font-display text-lg font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  @{{ reg.username }}
                </span>
                <span
                  class="rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase"
                  :class="approvalBadgeClass(getApprovalStatus(reg))"
                >
                  {{ t(`moderation.approvalStatus.${getApprovalStatus(reg)}`) }}
                </span>
              </div>
              <p class="font-mono text-xs font-bold text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                {{ reg.email }}
                <span v-if="reg.created_at || reg.requested_at">
                  · {{ t('moderation.submittedAt', { date: formatDateTime(reg.created_at || reg.requested_at) }) }}
                </span>
              </p>
            </div>

            <div class="flex flex-wrap items-center gap-2">
              <button
                v-if="getApprovalStatus(reg) === 'pending' || getApprovalStatus(reg) === 'rejected'"
                type="button"
                :disabled="processingRegistrationId === reg.id"
                class="btn-street bg-[var(--tier-accent)] px-4 py-2 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                @click="approveUserAccount(reg)"
              >
                <Check class="h-3.5 w-3.5 shrink-0" />
                <span>{{ processingRegistrationId === reg.id ? t('moderation.approvingBtn') : t('moderation.actionApprove') }}</span>
              </button>

              <button
                v-if="getApprovalStatus(reg) === 'pending'"
                type="button"
                :disabled="processingRegistrationId === reg.id"
                class="btn-street bg-[var(--kr-crimson)] px-4 py-2 text-xs text-white"
                @click="openRejectModal(reg)"
              >
                <X class="h-3.5 w-3.5 shrink-0" />
                <span>{{ t('moderation.actionReject') }}</span>
              </button>
            </div>
          </div>

          <div class="min-w-0 rounded-[20px] border-2 border-[var(--kr-outline)]/25 bg-[var(--kr-surface)] p-4">
            <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--tier-muted)]">
              {{ t('moderation.registrationReasonLabel') }}
            </p>
            <p class="mt-1.5 whitespace-pre-wrap text-sm font-medium leading-relaxed text-[var(--tier-ink)] [overflow-wrap:anywhere]">
              {{ reg.registration_reason || t('moderation.noReasonProvided') }}
            </p>
          </div>

          <div
            v-if="reg.rejection_reason"
            class="min-w-0 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] p-4"
          >
            <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-[var(--kr-crimson-ink)]">
              {{ t('moderation.rejectionReasonLabel') }}
            </p>
            <p class="mt-1.5 whitespace-pre-wrap text-sm font-medium leading-relaxed text-[var(--tier-ink)] [overflow-wrap:anywhere]">
              {{ reg.rejection_reason }}
            </p>
          </div>
        </article>
      </div>
    </div>

    <!-- TAB 1: INBOX -->
    <div v-if="activeTab === 'inbox'" class="space-y-6">
      <div class="grid gap-3.5 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
        <button
          type="button"
          class="card-poster rounded-[22px] p-4 text-left"
          @click="switchTab('registrations')"
        >
          <p class="font-mono text-xs font-bold uppercase text-[var(--tier-muted)]">{{ t('moderation.statPendingRegistrations') }}</p>
          <p class="mt-1 font-display text-2xl font-extrabold tabular-nums text-[var(--kr-crimson)]">{{ inbox.counts.pending_registrations || 0 }}</p>
        </button>
        <button
          type="button"
          class="card-poster rounded-[22px] p-4 text-left"
          @click="switchTab('edit_requests')"
        >
          <p class="font-mono text-xs font-bold uppercase text-[var(--tier-muted)]">{{ t('moderation.statPendingEditRequests') }}</p>
          <p class="mt-1 font-display text-2xl font-extrabold tabular-nums text-[var(--kr-crimson)]">{{ inbox.counts.pending_edit_requests || 0 }}</p>
        </button>
        <div class="card-poster rounded-[22px] p-4">
          <p class="font-mono text-xs font-bold uppercase text-[var(--tier-muted)]">{{ t('moderation.statReports') }}</p>
          <p class="mt-1 font-display text-2xl font-extrabold tabular-nums">{{ inbox.counts.reports }}</p>
        </div>
        <div class="card-poster rounded-[22px] p-4">
          <p class="font-mono text-xs font-bold uppercase text-[var(--tier-muted)]">{{ t('moderation.statAutoFlags') }}</p>
          <p class="mt-1 font-display text-2xl font-extrabold tabular-nums">{{ inbox.counts.auto_flags }}</p>
        </div>
        <div class="card-poster rounded-[22px] p-4">
          <p class="font-mono text-xs font-bold uppercase text-[var(--tier-muted)]">{{ t('moderation.statPendingCats') }}</p>
          <p class="mt-1 font-display text-2xl font-extrabold tabular-nums">{{ inbox.counts.pending_categories }}</p>
        </div>
        <div class="card-poster rounded-[22px] p-4">
          <p class="font-mono text-xs font-bold uppercase text-[var(--tier-muted)]">{{ t('moderation.statPendingSubs') }}</p>
          <p class="mt-1 font-display text-2xl font-extrabold tabular-nums">{{ inbox.counts.pending_subcategories }}</p>
        </div>
      </div>

      <!-- Reports -->
      <div class="card-poster rounded-[24px] p-6">
        <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">{{ t('moderation.reportsTitle') }}</h2>
        <p v-if="!inbox.reports.length" class="mt-3 text-sm font-medium text-[var(--tier-muted)]">
          {{ t('moderation.reportsEmpty') }}
        </p>
        <div v-else class="mt-4 space-y-3">
          <div
            v-for="r in inbox.reports"
            :key="r.id"
            class="flex flex-col gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-4 sm:flex-row sm:items-center sm:justify-between"
          >
            <div class="min-w-0 flex-1 space-y-1">
              <div class="flex flex-wrap items-center gap-2 font-mono text-xs font-bold">
                <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2.5 py-0.5 uppercase">
                  {{ r.target_type }}
                </span>
                <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-crimson)] px-2.5 py-0.5 uppercase text-white">
                  {{ r.reason }}
                </span>
                <span v-if="r.reporter_username" class="text-[var(--tier-muted)]">
                  {{ t('moderation.fromUser', { username: r.reporter_username }) }}
                </span>
              </div>
              <p class="text-sm font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                {{ r.target_preview || r.target_id }}
              </p>
              <p v-if="r.details" class="text-xs text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                {{ r.details }}
              </p>
            </div>
            <div class="flex shrink-0 flex-wrap gap-2">
              <button type="button" class="btn-street bg-[var(--tier-accent)] px-3.5 py-2 text-xs text-[var(--tier-contrast-ink)]" @click="reportAction(r, 'approve')">
                {{ t('moderation.actionApprove') }}
              </button>
              <button type="button" class="btn-street bg-[var(--kr-surface)] px-3.5 py-2 text-xs text-[var(--tier-ink)]" @click="reportAction(r, 'hide')">
                {{ t('moderation.actionHide') }}
              </button>
              <button type="button" class="btn-street bg-[var(--kr-crimson)] px-3.5 py-2 text-xs text-white" @click="reportAction(r, 'delete')">
                {{ t('moderation.actionDelete') }}
              </button>
              <button type="button" class="btn-street bg-[var(--kr-surface)] px-3.5 py-2 text-xs text-[var(--tier-ink)]" @click="reportAction(r, 'warn')">
                {{ t('moderation.actionWarn') }}
              </button>
              <button type="button" class="btn-street bg-[var(--kr-surface-soft)] px-3.5 py-2 text-xs text-[var(--tier-muted)]" @click="reportAction(r, 'dismiss')">
                {{ t('moderation.actionDismiss') }}
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Auto-flags -->
      <div class="card-poster rounded-[24px] p-6">
        <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">{{ t('moderation.flagsTitle') }}</h2>
        <p v-if="!inbox.auto_flags.length" class="mt-3 text-sm font-medium text-[var(--tier-muted)]">
          {{ t('moderation.flagsEmpty') }}
        </p>
        <div v-else class="mt-4 space-y-3">
          <div
            v-for="f in inbox.auto_flags"
            :key="f.id"
            class="flex flex-col gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-4 sm:flex-row sm:items-center sm:justify-between"
          >
            <div class="min-w-0 flex-1 space-y-1">
              <div class="flex flex-wrap items-center gap-2 font-mono text-xs font-bold">
                <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-2.5 py-0.5 uppercase text-[var(--tier-contrast-ink)]">
                  {{ f.flag_type }}
                </span>
                <span v-if="f.username">@{{ f.username }}</span>
              </div>
              <p class="text-sm font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                {{ f.target_preview || f.target_id }}
              </p>
              <p class="text-xs text-[var(--tier-muted)] [overflow-wrap:anywhere]">{{ f.details }}</p>
            </div>
            <div class="flex shrink-0 flex-wrap gap-2">
              <button type="button" class="btn-street bg-[var(--tier-accent)] px-3.5 py-2 text-xs text-[var(--tier-contrast-ink)]" @click="flagAction(f, 'approve')">
                {{ t('moderation.actionApprove') }}
              </button>
              <button type="button" class="btn-street bg-[var(--kr-surface)] px-3.5 py-2 text-xs text-[var(--tier-ink)]" @click="flagAction(f, 'hide')">
                {{ t('moderation.actionHide') }}
              </button>
              <button type="button" class="btn-street bg-[var(--kr-crimson)] px-3.5 py-2 text-xs text-white" @click="flagAction(f, 'delete')">
                {{ t('moderation.actionDelete') }}
              </button>
              <button type="button" class="btn-street bg-[var(--kr-surface-soft)] px-3.5 py-2 text-xs text-[var(--tier-muted)]" @click="flagAction(f, 'dismiss')">
                {{ t('moderation.flagDismiss') }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB 2: MERGE & EDIT ITEMS -->
    <div v-if="activeTab === 'items'" class="grid gap-6 lg:grid-cols-2">
      <!-- Manage / Edit / Delete Item -->
      <div class="card-poster min-w-0 space-y-4 rounded-[24px] p-6">
        <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">{{ t('moderation.editItemTitle') }}</h2>

        <div>
          <span class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
            {{ t('moderation.editItemIdLabel') }}
          </span>

          <div
            v-if="selectedEditItem"
            class="flex flex-col gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3 sm:flex-row sm:items-center sm:justify-between"
          >
            <div class="flex min-w-0 flex-1 items-center gap-3">
              <div class="h-16 w-12 shrink-0 overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)]">
                <img
                  v-if="itemCoverUrl(selectedEditItem)"
                  :src="itemCoverUrl(selectedEditItem)"
                  :alt="selectedEditItem.title"
                  class="h-full w-full object-cover"
                />
                <div v-else class="bg-halftone flex h-full w-full items-center justify-center p-1 text-center">
                  <span class="font-mono text-[9px] font-bold text-[var(--tier-muted)]">KR</span>
                </div>
              </div>

              <div class="min-w-0 flex-1 space-y-1">
                <p class="font-display text-sm font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ selectedEditItem.title }}
                </p>
                <p v-if="itemSubcatLabel(selectedEditItem)" class="font-mono text-[11px] font-bold text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                  {{ itemSubcatLabel(selectedEditItem) }}
                </p>
                <div class="flex flex-wrap items-center gap-1.5">
                  <span
                    v-if="itemHasRatings(selectedEditItem)"
                    class="rounded-full border border-[var(--kr-outline)] px-2 py-0.5 font-mono text-[10px] font-bold tabular-nums"
                    :style="{
                      backgroundColor: getRankMeta(selectedEditItem.icon || selectedEditItem.avg_result).bg,
                      color: getRankMeta(selectedEditItem.icon || selectedEditItem.avg_result).text,
                    }"
                  >
                    {{ formatScore(selectedEditItem.avg_result) }}
                  </span>
                  <span class="rounded-full border border-[var(--kr-outline)]/40 bg-[var(--kr-surface)] px-2 py-0.5 font-mono text-[10px] font-bold tabular-nums text-[var(--tier-muted)]">
                    {{ tp('common.votes', selectedEditItem.ratings_count || 0) }}
                  </span>
                </div>
              </div>
            </div>

            <div class="flex shrink-0 flex-wrap items-center gap-2">
              <button
                type="button"
                class="btn-street bg-[var(--kr-surface)] px-3.5 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                @click="openItemPicker('edit')"
              >
                {{ t('moderation.changePickBtn') }}
              </button>
              <button
                type="button"
                class="btn-street h-8 w-8 shrink-0 rounded-full bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)] hover:bg-[var(--kr-danger-bg)] hover:text-[var(--kr-crimson-ink)]"
                :aria-label="t('moderation.clearPickBtn')"
                @click="clearPickedItem('edit')"
              >
                <X class="h-3.5 w-3.5" />
              </button>
            </div>
          </div>

          <button
            v-else
            type="button"
            class="flex w-full cursor-pointer items-center justify-between gap-3 rounded-[20px] border-2 border-dashed border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-4 text-left transition-colors hover:bg-[var(--tier-accent-soft)]"
            @click="openItemPicker('edit')"
          >
            <div class="min-w-0 flex-1">
              <p class="font-display text-sm font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                {{ t('moderation.pickItemBtn') }}
              </p>
              <p class="mt-0.5 font-mono text-xs text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                {{ t('moderation.editItemIdPlaceholder') }}
              </p>
            </div>
            <span class="btn-street shrink-0 bg-[var(--tier-accent)] px-4 py-2 text-xs text-[var(--tier-contrast-ink)]">
              <Search class="h-3.5 w-3.5 shrink-0" />
              <span>{{ t('moderation.pickItemBtn') }}</span>
            </span>
          </button>
        </div>

        <form v-if="selectedEditItem" class="space-y-4" @submit.prevent="submitItemEdit">
          <div>
            <label for="mod-edit-title" class="mb-1 block font-mono text-xs font-bold uppercase">{{ t('moderation.editTitleLabel') }}</label>
            <input id="mod-edit-title" v-model.trim="editForm.title" type="text" required maxlength="200" class="input-street" :placeholder="t('moderation.editTitlePlaceholder')" />
          </div>

          <div>
            <label for="mod-edit-desc" class="mb-1 block font-mono text-xs font-bold uppercase">{{ t('moderation.editDescLabel') }}</label>
            <textarea
              id="mod-edit-desc"
              v-model="editForm.description"
              rows="3"
              maxlength="5000"
              :placeholder="t('moderation.editDescPlaceholder')"
              class="input-street min-h-[96px] resize-y rounded-[20px] py-3"
            />
          </div>

          <div>
            <label for="edit-subcat-select" class="mb-1 block font-mono text-xs font-bold uppercase">{{ t('moderation.editSubcatLabel') }}</label>
            <StreetSelect
              id="edit-subcat-select"
              v-model="editForm.subcategory_id"
              :options="subcategorySelectOptions"
              :aria-label="t('moderation.editSubcatLabel')"
              :searchable="true"
            />
          </div>

          <div>
            <label for="mod-edit-reason" class="mb-1 block font-mono text-xs font-bold uppercase">{{ t('moderation.editReasonLabel') }}</label>
            <input id="mod-edit-reason" v-model.trim="editForm.reason" type="text" class="input-street" :placeholder="t('moderation.editReasonPlaceholder')" />
          </div>

          <button type="submit" class="btn-street bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]">
            {{ t('moderation.editSaveBtn') }}
          </button>
        </form>

        <!-- Permanent Delete Zone -->
        <div
          v-if="selectedEditItem"
          class="space-y-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] p-4"
        >
          <div class="min-w-0">
            <p class="font-mono text-xs font-bold uppercase tracking-wider text-[var(--kr-crimson-ink)]">
              {{ t('moderation.deleteItemZoneTitle') }}
            </p>
            <p class="mt-1 text-xs font-medium text-[var(--tier-ink)] [overflow-wrap:anywhere]">
              {{ t('moderation.deleteItemZoneDesc') }}
            </p>
          </div>
          <button
            type="button"
            class="btn-street w-full bg-[var(--kr-crimson)] px-5 py-2.5 text-xs text-white hover:opacity-90"
            @click="deleteItemPermanently"
          >
            <Trash2 class="h-3.5 w-3.5 shrink-0" />
            <span>{{ t('moderation.deleteItemBtn') }}</span>
          </button>
        </div>
      </div>

      <!-- Merge duplicates -->
      <form class="card-poster min-w-0 space-y-4 rounded-[24px] p-6" @submit.prevent="submitMerge">
        <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">{{ t('moderation.mergeTitle') }}</h2>
        <p class="text-xs font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
          {{ t('moderation.mergeDesc') }}
        </p>

        <!-- Slot 1: Duplicate (will be deleted) -->
        <div>
          <span class="mb-1.5 block font-mono text-xs font-bold uppercase">{{ t('moderation.mergeSourceLabel') }}</span>
          <div
            v-if="mergeSourceItem"
            class="flex flex-col gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3 sm:flex-row sm:items-center sm:justify-between"
          >
            <div class="flex min-w-0 flex-1 items-center gap-3">
              <div class="h-14 w-10 shrink-0 overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)]">
                <img
                  v-if="itemCoverUrl(mergeSourceItem)"
                  :src="itemCoverUrl(mergeSourceItem)"
                  :alt="mergeSourceItem.title"
                  class="h-full w-full object-cover"
                />
                <div v-else class="bg-halftone flex h-full w-full items-center justify-center p-1 text-center">
                  <span class="font-mono text-[9px] font-bold text-[var(--tier-muted)]">KR</span>
                </div>
              </div>
              <div class="min-w-0 flex-1 space-y-0.5">
                <p class="font-display text-sm font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ mergeSourceItem.title }}
                </p>
                <p v-if="itemSubcatLabel(mergeSourceItem)" class="font-mono text-[10px] font-bold text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                  {{ itemSubcatLabel(mergeSourceItem) }}
                </p>
                <p class="font-mono text-[10px] font-bold tabular-nums text-[var(--tier-muted)]">
                  {{ tp('common.votes', mergeSourceItem.ratings_count || 0) }}
                </p>
              </div>
            </div>

            <div class="flex shrink-0 items-center gap-2">
              <button
                type="button"
                class="btn-street bg-[var(--kr-surface)] px-3.5 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                @click="openItemPicker('merge_source')"
              >
                {{ t('moderation.changePickBtn') }}
              </button>
              <button
                type="button"
                class="btn-street h-8 w-8 shrink-0 rounded-full bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)] hover:bg-[var(--kr-danger-bg)] hover:text-[var(--kr-crimson-ink)]"
                :aria-label="t('moderation.clearPickBtn')"
                @click="clearPickedItem('merge_source')"
              >
                <X class="h-3.5 w-3.5" />
              </button>
            </div>
          </div>

          <button
            v-else
            type="button"
            class="flex w-full cursor-pointer items-center justify-between gap-3 rounded-[20px] border-2 border-dashed border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-3.5 text-left transition-colors hover:bg-[var(--kr-danger-bg)]/50"
            @click="openItemPicker('merge_source')"
          >
            <span class="min-w-0 font-display text-sm font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
              {{ t('moderation.pickDuplicateBtn') }}
            </span>
            <Search class="h-4 w-4 shrink-0 text-[var(--kr-crimson)]" />
          </button>
        </div>

        <!-- Slot 2: Primary (will stay) -->
        <div>
          <span class="mb-1.5 block font-mono text-xs font-bold uppercase">{{ t('moderation.mergeTargetLabel') }}</span>
          <div
            v-if="mergeTargetItem"
            class="flex flex-col gap-3 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3 sm:flex-row sm:items-center sm:justify-between"
          >
            <div class="flex min-w-0 flex-1 items-center gap-3">
              <div class="h-14 w-10 shrink-0 overflow-hidden rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)]">
                <img
                  v-if="itemCoverUrl(mergeTargetItem)"
                  :src="itemCoverUrl(mergeTargetItem)"
                  :alt="mergeTargetItem.title"
                  class="h-full w-full object-cover"
                />
                <div v-else class="bg-halftone flex h-full w-full items-center justify-center p-1 text-center">
                  <span class="font-mono text-[9px] font-bold text-[var(--tier-muted)]">KR</span>
                </div>
              </div>
              <div class="min-w-0 flex-1 space-y-0.5">
                <p class="font-display text-sm font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                  {{ mergeTargetItem.title }}
                </p>
                <p v-if="itemSubcatLabel(mergeTargetItem)" class="font-mono text-[10px] font-bold text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                  {{ itemSubcatLabel(mergeTargetItem) }}
                </p>
                <p class="font-mono text-[10px] font-bold tabular-nums text-[var(--tier-muted)]">
                  {{ tp('common.votes', mergeTargetItem.ratings_count || 0) }}
                </p>
              </div>
            </div>

            <div class="flex shrink-0 items-center gap-2">
              <button
                type="button"
                class="btn-street bg-[var(--kr-surface)] px-3.5 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                @click="openItemPicker('merge_target')"
              >
                {{ t('moderation.changePickBtn') }}
              </button>
              <button
                type="button"
                class="btn-street h-8 w-8 shrink-0 rounded-full bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)] hover:bg-[var(--kr-danger-bg)] hover:text-[var(--kr-crimson-ink)]"
                :aria-label="t('moderation.clearPickBtn')"
                @click="clearPickedItem('merge_target')"
              >
                <X class="h-3.5 w-3.5" />
              </button>
            </div>
          </div>

          <button
            v-else
            type="button"
            class="flex w-full cursor-pointer items-center justify-between gap-3 rounded-[20px] border-2 border-dashed border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-4 py-3.5 text-left transition-colors hover:bg-[var(--tier-accent-soft)]"
            @click="openItemPicker('merge_target')"
          >
            <span class="min-w-0 font-display text-sm font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
              {{ t('moderation.pickPrimaryBtn') }}
            </span>
            <Search class="h-4 w-4 shrink-0 text-[var(--tier-ink)]" />
          </button>
        </div>

        <div>
          <label for="mod-merge-reason" class="mb-1 block font-mono text-xs font-bold uppercase">{{ t('moderation.mergeReasonLabel') }}</label>
          <input id="mod-merge-reason" v-model.trim="mergeForm.reason" type="text" class="input-street" :placeholder="t('moderation.mergeReasonPlaceholder')" />
        </div>
        <button
          type="submit"
          :disabled="!mergeSourceItem || !mergeTargetItem"
          class="btn-street bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
        >
          {{ t('moderation.mergeBtn') }}
        </button>
      </form>
    </div>

    <!-- TAB 3: USERS -->
    <div v-if="activeTab === 'users'" class="card-poster space-y-4 rounded-[24px] p-6">
      <div class="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <h2 class="min-w-0 font-display text-xl font-extrabold text-[var(--tier-ink)]">{{ t('moderation.usersTitle') }}</h2>
        <input
          v-model.trim="userQuery"
          type="text"
          :placeholder="t('moderation.usersSearchPlaceholder')"
          class="input-street w-full sm:max-w-xs"
          @input="loadUsers"
        />
      </div>

      <div class="space-y-3">
        <div
          v-for="u in users"
          :key="u.id"
          class="flex flex-col gap-4 rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-5"
        >
          <!-- Layer 1: User info (left) + Role selector (right) -->
          <div class="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div class="flex min-w-0 flex-1 items-start gap-3.5">
              <img
                v-if="u.avatar_url"
                :src="resolveMediaUrl(u.avatar_url)"
                :alt="u.username"
                class="h-11 w-11 shrink-0 rounded-full border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] object-cover"
              />
              <div class="min-w-0 flex-1">
                <div class="flex flex-wrap items-center gap-2">
                  <router-link :to="`/u/${safePathSegment(u.username)}`" class="font-display text-base font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere] hover:underline">
                    @{{ u.username }}
                  </router-link>
                  <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase">
                    {{ u.role }}
                  </span>
                  <span
                    class="rounded-full border border-[var(--kr-outline)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase"
                    :class="approvalBadgeClass(getApprovalStatus(u))"
                  >
                    {{ t(`moderation.approvalStatus.${getApprovalStatus(u)}`) }}
                  </span>
                  <span v-if="u.is_shadowbanned" class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-crimson)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-white">
                    {{ t('moderation.shadowbanBadge') }}
                  </span>
                  <span v-if="u.frozen_until" class="rounded-full border border-[var(--kr-outline)] bg-[var(--tier-accent)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-contrast-ink)]">
                    {{ t('moderation.frozenBadge') }}
                  </span>
                  <span
                    v-if="u.avatar_locked"
                    class="inline-flex items-center gap-1 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--kr-crimson-ink)]"
                  >
                    <Lock class="h-3 w-3 shrink-0" />
                    <span>{{ t('moderation.avatarLockedBadge') }}</span>
                  </span>
                  <span
                    v-if="u.bio_locked"
                    class="inline-flex items-center gap-1 rounded-full border border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] px-2.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[var(--kr-crimson-ink)]"
                  >
                    <Lock class="h-3 w-3 shrink-0" />
                    <span>{{ t('moderation.bioLockedBadge') }}</span>
                  </span>
                </div>

                <p class="mt-1.5 break-words font-mono text-xs text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                  {{ u.email }} · {{ t('moderation.warningsCount', { count: u.warnings_count }) }}
                </p>

                <div
                  v-if="u.bio"
                  class="mt-2 rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] px-3.5 py-2 text-xs font-medium text-[var(--tier-ink)] [overflow-wrap:anywhere]"
                >
                  <span class="mr-1.5 font-mono text-[10px] font-bold uppercase text-[var(--tier-muted)]">
                    {{ t('moderation.userBioLabel') }}
                  </span>
                  <span>{{ u.bio }}</span>
                </div>

                <p
                  v-if="u.avatar_locked && u.avatar_lock_reason"
                  class="mt-1.5 font-mono text-[11px] font-bold text-[var(--kr-crimson-ink)] [overflow-wrap:anywhere]"
                >
                  {{ t('moderation.avatarLockReason', { reason: u.avatar_lock_reason }) }}
                </p>
                <p
                  v-if="u.bio_locked && u.bio_lock_reason"
                  class="mt-1 font-mono text-[11px] font-bold text-[var(--kr-crimson-ink)] [overflow-wrap:anywhere]"
                >
                  {{ t('moderation.bioLockReason', { reason: u.bio_lock_reason }) }}
                </p>
              </div>
            </div>

            <div v-if="isAdmin" class="w-full shrink-0 sm:w-48">
              <StreetSelect
                :model-value="u.role"
                :options="roleOptions"
                :aria-label="u.username"
                size="sm"
                @update:model-value="(val) => changeRole(u, val)"
              />
            </div>
          </div>

          <!-- Layer 2: User Moderation Actions -->
          <div class="flex flex-wrap items-center gap-2 border-t border-[var(--kr-outline)]/15 pt-3.5">
            <button
              v-if="getApprovalStatus(u) === 'pending' || getApprovalStatus(u) === 'rejected'"
              type="button"
              :disabled="processingRegistrationId === u.id"
              class="btn-street bg-[var(--tier-accent)] px-3.5 py-2 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
              @click="approveUserAccount(u)"
            >
              <Check class="h-3.5 w-3.5 shrink-0" />
              <span>{{ processingRegistrationId === u.id ? t('moderation.approvingBtn') : t('moderation.approveAccountBtn') }}</span>
            </button>
            <button
              type="button"
              class="btn-street bg-[var(--kr-surface)] px-3.5 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
              @click="toggleShadowban(u)"
            >
              {{ u.is_shadowbanned ? t('moderation.unshadowban') : t('moderation.shadowban') }}
            </button>
            <button
              type="button"
              class="btn-street bg-[var(--kr-surface)] px-3.5 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent-soft)]"
              @click="freezeUser(u, u.frozen_until ? 0 : 7)"
            >
              {{ u.frozen_until ? t('moderation.unfreeze') : t('moderation.freeze7d') }}
            </button>
            <button
              type="button"
              class="btn-street bg-[var(--kr-surface)] px-3.5 py-2 text-xs text-[var(--kr-crimson)] hover:bg-[var(--kr-danger-bg)]"
              @click="warnUser(u)"
            >
              {{ t('moderation.warnBtn') }}
            </button>
            <template v-if="canModerateUser(u)">
              <button
                v-if="u.avatar_url"
                type="button"
                class="btn-street bg-[var(--kr-danger-bg)] px-3.5 py-2 text-xs text-[var(--kr-crimson-ink)] hover:bg-[var(--kr-crimson)] hover:text-white"
                @click="openProfileModModal(u, 'clear_avatar')"
              >
                {{ t('moderation.clearAvatarBtn') }}
              </button>
              <button
                v-if="u.bio"
                type="button"
                class="btn-street bg-[var(--kr-danger-bg)] px-3.5 py-2 text-xs text-[var(--kr-crimson-ink)] hover:bg-[var(--kr-crimson)] hover:text-white"
                @click="openProfileModModal(u, 'clear_bio')"
              >
                {{ t('moderation.clearBioBtn') }}
              </button>
              <button
                type="button"
                :disabled="profileModBusyKey === `${u.id}:avatar`"
                class="btn-street px-3.5 py-2 text-xs"
                :class="
                  u.avatar_locked
                    ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]'
                    : 'bg-[var(--kr-surface)] text-[var(--kr-crimson)] hover:bg-[var(--kr-danger-bg)]'
                "
                @click="u.avatar_locked ? unlockUserProfileField(u, 'avatar') : openProfileModModal(u, 'lock_avatar')"
              >
                {{ u.avatar_locked ? t('moderation.unlockAvatarBtn') : t('moderation.lockAvatarBtn') }}
              </button>
              <button
                type="button"
                :disabled="profileModBusyKey === `${u.id}:bio`"
                class="btn-street px-3.5 py-2 text-xs"
                :class="
                  u.bio_locked
                    ? 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]'
                    : 'bg-[var(--kr-surface)] text-[var(--kr-crimson)] hover:bg-[var(--kr-danger-bg)]'
                "
                @click="u.bio_locked ? unlockUserProfileField(u, 'bio') : openProfileModModal(u, 'lock_bio')"
              >
                {{ u.bio_locked ? t('moderation.unlockBioBtn') : t('moderation.lockBioBtn') }}
              </button>
            </template>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB: CATEGORIES & SUBCATEGORIES -->
    <div v-if="activeTab === 'categories'" class="space-y-6">
      <!-- Section 1: Manage & Create Categories -->
      <div class="grid gap-6 lg:grid-cols-12">
        <!-- Edit / Delete Existing Category -->
        <div class="card-poster min-w-0 space-y-4 rounded-[24px] p-6 lg:col-span-7">
          <div class="flex flex-wrap items-center justify-between gap-3">
            <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
              {{ t('moderation.categories.manageTitle') }}
            </h2>
            <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-0.5 font-mono text-xs font-bold tabular-nums text-[var(--tier-ink)]">
              {{ categoriesList.length }}
            </span>
          </div>

          <div v-if="loadingCategories" class="h-32 animate-pulse rounded-[20px] border-2 border-[var(--kr-outline)]/20 bg-[var(--kr-surface-soft)]" />

          <p
            v-else-if="!categoriesList.length"
            class="rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] p-5 text-center text-sm font-medium text-[var(--tier-muted)]"
          >
            {{ t('moderation.categories.emptyList') }}
          </p>

          <template v-else>
            <div>
              <label for="mod-cat-select" class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                {{ t('moderation.categories.selectLabel') }}
              </label>
              <StreetSelect
                id="mod-cat-select"
                :model-value="selectedCategoryId"
                :options="categoryManageSelectOptions"
                :placeholder="t('moderation.categories.selectPlaceholder')"
                :aria-label="t('moderation.categories.selectLabel')"
                :searchable="true"
                @update:model-value="onSelectCategory"
              />
            </div>

            <form v-if="selectedCategory" class="space-y-4 pt-1" @submit.prevent="submitSaveCategory">
              <div>
                <label for="mod-cat-name" class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                  {{ t('moderation.categories.nameLabel') }}
                </label>
                <input
                  id="mod-cat-name"
                  v-model.trim="editCatForm.name"
                  type="text"
                  required
                  minlength="2"
                  maxlength="120"
                  :placeholder="t('moderation.categories.namePlaceholder')"
                  class="input-street"
                />
              </div>

              <div class="grid gap-4 sm:grid-cols-2 sm:items-end">
                <div class="min-w-0">
                  <label for="mod-cat-preset" class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                    {{ t('moderation.categories.presetLabel') }}
                  </label>
                  <StreetSelect
                    id="mod-cat-preset"
                    v-model="editCatForm.rubric_preset"
                    :options="rubricPresetOptions"
                    :aria-label="t('moderation.categories.presetLabel')"
                  />
                </div>

                <div class="min-w-0">
                  <label for="mod-cat-meta" class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                    {{ t('moderation.categories.metaLabel') }}
                  </label>
                  <StreetSelect
                    id="mod-cat-meta"
                    v-model="editCatForm.meta_template"
                    :options="metaTemplateOptions"
                    :aria-label="t('moderation.categories.metaLabel')"
                  />
                </div>
              </div>

              <div class="flex flex-wrap items-center justify-between gap-3 pt-1">
                <button
                  type="submit"
                  class="btn-street bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                >
                  <Check class="h-3.5 w-3.5 shrink-0" />
                  <span>{{ t('moderation.categories.saveCategoryBtn') }}</span>
                </button>

                <button
                  type="button"
                  class="btn-street bg-[var(--kr-crimson)] px-5 py-2.5 text-xs text-white hover:opacity-90"
                  @click="requestDeleteCategory"
                >
                  <Trash2 class="h-3.5 w-3.5 shrink-0" />
                  <span>{{ t('moderation.categories.deleteCategoryBtn') }}</span>
                </button>
              </div>
            </form>
          </template>
        </div>

        <!-- Create New Category -->
        <form class="card-poster min-w-0 space-y-4 rounded-[24px] p-6 lg:col-span-5" @submit.prevent="submitCreateCategory">
          <div class="flex items-center gap-2">
            <FolderKanban class="h-5 w-5 shrink-0 text-[var(--tier-ink)]" />
            <h2 class="min-w-0 font-display text-xl font-extrabold text-[var(--tier-ink)]">
              {{ t('moderation.categories.createTitle') }}
            </h2>
          </div>

          <div>
            <label for="mod-new-cat-name" class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
              {{ t('moderation.categories.nameLabel') }}
            </label>
            <input
              id="mod-new-cat-name"
              v-model.trim="newCatForm.name"
              type="text"
              required
              minlength="2"
              maxlength="120"
              :placeholder="t('moderation.categories.createNamePlaceholder')"
              class="input-street"
            />
          </div>

          <div class="grid gap-4 sm:grid-cols-2 sm:items-end">
            <div class="min-w-0">
              <label for="mod-new-cat-preset" class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                {{ t('moderation.categories.presetLabel') }}
              </label>
              <StreetSelect
                id="mod-new-cat-preset"
                v-model="newCatForm.rubric_preset"
                :options="rubricPresetOptions"
                :aria-label="t('moderation.categories.presetLabel')"
              />
            </div>

            <div class="min-w-0">
              <label for="mod-new-cat-meta" class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                {{ t('moderation.categories.metaLabel') }}
              </label>
              <StreetSelect
                id="mod-new-cat-meta"
                v-model="newCatForm.meta_template"
                :options="metaTemplateOptions"
                :aria-label="t('moderation.categories.metaLabel')"
              />
            </div>
          </div>

          <button
            type="submit"
            class="btn-street w-full bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
          >
            <Plus class="h-3.5 w-3.5 shrink-0" />
            <span>{{ t('moderation.categories.createBtn') }}</span>
          </button>
        </form>
      </div>

      <!-- Section 2: Subcategories of Selected Category -->
      <div v-if="selectedCategory" class="card-poster space-y-5 rounded-[24px] p-6">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div class="min-w-0">
            <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
              {{ t('moderation.categories.subcategoriesTitle') }} · {{ translateSeededName(selectedCategory.name) }}
            </h2>
          </div>
          <span class="rounded-full border border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-3 py-1 font-mono text-xs font-bold tabular-nums text-[var(--tier-ink)]">
            {{ tp('common.subcategories', categorySubcategories.length) }}
          </span>
        </div>

        <!-- Add Subcategory Inline Form -->
        <form class="flex flex-col gap-3 sm:flex-row sm:items-end" @submit.prevent="submitAddSubcategory">
          <div class="min-w-0 flex-1">
            <label for="mod-new-subcat-name" class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
              {{ t('moderation.categories.addSubcategoryLabel') }}
            </label>
            <input
              id="mod-new-subcat-name"
              v-model.trim="newSubcatName"
              type="text"
              required
              minlength="2"
              maxlength="120"
              :placeholder="t('moderation.categories.addSubcategoryPlaceholder')"
              class="input-street"
            />
          </div>
          <button
            type="submit"
            class="btn-street shrink-0 bg-[var(--tier-accent)] px-5 py-2.5 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
          >
            <Plus class="h-3.5 w-3.5 shrink-0" />
            <span>{{ t('moderation.categories.addSubcategoryBtn') }}</span>
          </button>
        </form>

        <div v-if="loadingCategorySubcats" class="space-y-3">
          <div
            v-for="n in 3"
            :key="n"
            class="h-16 animate-pulse rounded-[20px] border-2 border-[var(--kr-outline)]/20 bg-[var(--kr-surface-soft)]"
          />
        </div>

        <p
          v-else-if="!categorySubcategories.length"
          class="rounded-[20px] border-2 border-dashed border-[var(--kr-outline)]/30 bg-[var(--kr-surface-soft)] p-6 text-center text-sm font-medium text-[var(--tier-muted)]"
        >
          {{ t('moderation.categories.subcategoriesEmpty') }}
        </p>

        <div v-else class="space-y-3">
          <div
            v-for="sub in categorySubcategories"
            :key="sub.id"
            class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-4"
          >
            <!-- Inline Rename Mode -->
            <form
              v-if="editingSubcatId === sub.id"
              class="flex flex-col gap-3 sm:flex-row sm:items-end"
              @submit.prevent="submitRenameSubcat(sub)"
            >
              <div class="min-w-0 flex-1">
                <label :for="`edit-sub-${sub.id}`" class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                  {{ t('moderation.categories.renameBtn') }}
                </label>
                <input
                  :id="`edit-sub-${sub.id}`"
                  v-model.trim="editingSubcatName"
                  type="text"
                  required
                  minlength="2"
                  maxlength="120"
                  class="input-street"
                />
              </div>
              <div class="flex shrink-0 flex-wrap items-center gap-2">
                <button
                  type="submit"
                  class="btn-street bg-[var(--tier-accent)] px-4 py-2 text-xs text-[var(--tier-contrast-ink)] hover:bg-[var(--tier-accent-hover)]"
                >
                  <Check class="h-3.5 w-3.5 shrink-0" />
                  <span>{{ t('common.save') }}</span>
                </button>
                <button
                  type="button"
                  class="btn-street bg-[var(--kr-surface)] px-3.5 py-2 text-xs text-[var(--tier-ink)]"
                  @click="cancelRenameSubcat"
                >
                  {{ t('common.cancel') }}
                </button>
              </div>
            </form>

            <!-- Normal Display Mode -->
            <div
              v-else
              class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between"
            >
              <div class="min-w-0 flex-1 space-y-1">
                <div class="flex flex-wrap items-center gap-2">
                  <p class="font-display text-base font-extrabold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                    {{ translateSeededName(sub.name) }}
                  </p>
                  <span
                    v-if="translateSeededName(sub.name) !== sub.name"
                    class="rounded-full border border-[var(--kr-outline)]/35 bg-[var(--kr-surface)] px-2.5 py-0.5 font-mono text-[10px] font-bold text-[var(--tier-muted)] [overflow-wrap:anywhere]"
                  >
                    {{ sub.name }}
                  </span>
                </div>
                <p class="font-mono text-xs font-bold tabular-nums text-[var(--tier-muted)]">
                  {{ tp('common.items', sub.items_count || 0) }}
                </p>
              </div>

              <div class="flex shrink-0 flex-wrap items-center gap-2">
                <button
                  type="button"
                  class="btn-street bg-[var(--kr-surface)] px-3.5 py-2 text-xs text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                  @click="startRenameSubcat(sub)"
                >
                  <Pencil class="h-3.5 w-3.5 shrink-0" />
                  <span>{{ t('moderation.categories.renameBtn') }}</span>
                </button>
                <button
                  type="button"
                  class="btn-street bg-[var(--kr-crimson)] px-3.5 py-2 text-xs text-white hover:opacity-90"
                  @click="requestDeleteSubcat(sub)"
                >
                  <Trash2 class="h-3.5 w-3.5 shrink-0" />
                  <span>{{ t('common.delete') }}</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB 4: AUDIT LOG -->
    <div v-if="activeTab === 'audit'" class="card-poster space-y-4 rounded-[24px] p-6">
      <h2 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">{{ t('moderation.auditTitle') }}</h2>
      <div v-if="!auditLogs.length" class="text-sm font-medium text-[var(--tier-muted)]">{{ t('moderation.auditEmpty') }}</div>
      <div v-else class="space-y-2.5">
        <div
          v-for="log in auditLogs"
          :key="log.id"
          class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] p-3.5 text-xs"
        >
          <div class="flex flex-wrap items-center justify-between gap-2 font-mono font-bold">
            <span class="[overflow-wrap:anywhere]">@{{ log.actor_username }} → {{ log.action }} ({{ log.target_type }}:{{ log.target_id.slice(0, 8) }})</span>
            <span class="text-[var(--tier-muted)]">{{ formatDate(log.created_at) }}</span>
          </div>
          <p v-if="log.reason" class="mt-1 text-[var(--tier-ink)] [overflow-wrap:anywhere]">
            {{ t('moderation.auditReason', { reason: log.reason }) }}
          </p>
        </div>
      </div>
    </div>

    <!-- Reject Registration Modal -->
    <Teleport to="body">
      <Transition name="page-fade">
        <div
          v-if="rejectTarget"
          class="fixed inset-0 z-[90] flex items-center justify-center bg-[#040818]/65 p-4 backdrop-blur-sm overscroll-contain"
          role="dialog"
          aria-modal="true"
          :aria-label="t('moderation.rejectModalTitle')"
          @click.self="closeRejectModal"
        >
          <div class="w-full max-w-md rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[8px_8px_0px_var(--kr-shadow)]">
            <div class="flex items-center justify-between gap-3">
              <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
                {{ t('moderation.rejectModalTitle') }}
              </h3>
              <button
                type="button"
                class="btn-street h-9 w-9 shrink-0 bg-[var(--kr-surface-soft)] p-0 text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                :aria-label="t('common.close')"
                @click="closeRejectModal"
              >
                <X class="h-4 w-4" />
              </button>
            </div>

            <div class="mt-2 min-w-0 space-y-0.5">
              <p class="text-sm font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
                {{ t('moderation.rejectModalDesc', { username: rejectTarget.username }) }}
              </p>
              <p class="font-mono text-xs font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]">
                {{ rejectTarget.email }}
              </p>
            </div>

            <form class="mt-4 space-y-4" @submit.prevent="submitRejectRegistration">
              <div>
                <div class="mb-1.5 flex items-baseline justify-between gap-2">
                  <label for="reject-reason-input" class="font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                    {{ t('moderation.rejectReasonLabel') }}
                  </label>
                  <span class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                    {{ t('moderation.rejectReasonMinHint', { count: Math.min(rejectReason.trim().length, 5) }) }}
                  </span>
                </div>
                <textarea
                  id="reject-reason-input"
                  v-model="rejectReason"
                  rows="4"
                  minlength="5"
                  maxlength="1000"
                  required
                  :placeholder="t('moderation.rejectReasonPlaceholder')"
                  class="input-street min-h-[112px] resize-y rounded-[20px] py-3"
                />
              </div>

              <div
                v-if="rejectError"
                class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] p-3 text-xs font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]"
              >
                {{ rejectError }}
              </div>

              <div class="flex flex-wrap items-center justify-end gap-2.5 pt-2">
                <button
                  type="button"
                  :disabled="rejectSubmitting"
                  class="btn-street bg-[var(--kr-surface-soft)] px-4 py-2 text-xs text-[var(--tier-ink)]"
                  @click="closeRejectModal"
                >
                  {{ t('common.cancel') }}
                </button>
                <button
                  type="submit"
                  :disabled="rejectSubmitting || rejectReason.trim().length < 5"
                  class="btn-street bg-[var(--kr-crimson)] px-5 py-2.5 text-xs text-white"
                >
                  {{ rejectSubmitting ? t('moderation.rejectingBtn') : t('moderation.rejectConfirmBtn') }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </Transition>
    </Teleport>
    <!-- Reject Edit Request Modal -->
    <Teleport to="body">
      <Transition name="page-fade">
        <div
          v-if="editRejectTarget"
          class="fixed inset-0 z-[90] flex items-center justify-center bg-[#040818]/65 p-4 backdrop-blur-sm overscroll-contain"
          role="dialog"
          aria-modal="true"
          :aria-label="t('moderation.editRequests.rejectModalTitle')"
          @click.self="closeEditRejectModal"
        >
          <div class="w-full max-w-md rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[8px_8px_0px_var(--kr-shadow)]">
            <div class="flex items-center justify-between gap-3">
              <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
                {{ t('moderation.editRequests.rejectModalTitle') }}
              </h3>
              <button
                type="button"
                class="btn-street h-9 w-9 shrink-0 bg-[var(--kr-surface-soft)] p-0 text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                :aria-label="t('common.close')"
                @click="closeEditRejectModal"
              >
                <X class="h-4 w-4" />
              </button>
            </div>

            <p class="mt-2 text-sm font-medium text-[var(--tier-muted)] [overflow-wrap:anywhere]">
              {{ t('moderation.editRequests.rejectModalDesc', { username: editRejectTarget.requester_username || t('common.anonymous') }) }}
            </p>

            <form class="mt-4 space-y-4" @submit.prevent="submitRejectEditRequest">
              <div>
                <div class="mb-1.5 flex items-baseline justify-between gap-2">
                  <label for="edit-reject-comment-input" class="font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                    {{ t('moderation.editRequests.rejectReasonLabel') }}
                  </label>
                  <span class="font-mono text-[11px] font-bold text-[var(--tier-muted)]">
                    {{ t('moderation.editRequests.rejectReasonMinHint', { count: Math.min(editRejectComment.trim().length, 3) }) }}
                  </span>
                </div>
                <textarea
                  id="edit-reject-comment-input"
                  v-model="editRejectComment"
                  rows="4"
                  minlength="3"
                  maxlength="500"
                  required
                  :placeholder="t('moderation.editRequests.rejectReasonPlaceholder')"
                  class="input-street min-h-[112px] resize-y rounded-[20px] py-3"
                />
              </div>

              <div
                v-if="editRejectError"
                class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] p-3 text-xs font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]"
              >
                {{ editRejectError }}
              </div>

              <div class="flex flex-wrap items-center justify-end gap-2.5 pt-2">
                <button
                  type="button"
                  :disabled="editRejectSubmitting"
                  class="btn-street bg-[var(--kr-surface-soft)] px-4 py-2 text-xs text-[var(--tier-ink)]"
                  @click="closeEditRejectModal"
                >
                  {{ t('common.cancel') }}
                </button>
                <button
                  type="submit"
                  :disabled="editRejectSubmitting || editRejectComment.trim().length < 3"
                  class="btn-street bg-[var(--kr-crimson)] px-5 py-2.5 text-xs text-white"
                >
                  {{ editRejectSubmitting ? t('moderation.rejectingBtn') : t('moderation.editRequests.rejectConfirmBtn') }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </Transition>
    </Teleport>

    <Teleport to="body">
      <Transition name="page-fade">
        <div
          v-if="profileModTarget"
          class="fixed inset-0 z-[90] flex items-center justify-center bg-[#040818]/65 p-4 backdrop-blur-sm overscroll-contain"
          role="dialog"
          aria-modal="true"
          :aria-label="profileModModalTitle"
          @click.self="closeProfileModModal"
        >
          <div class="w-full max-w-md rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] p-6 shadow-[8px_8px_0px_var(--kr-shadow)]">
            <div class="flex items-center justify-between gap-3">
              <h3 class="font-display text-xl font-extrabold text-[var(--tier-ink)]">
                {{ profileModModalTitle }}
              </h3>
              <button
                type="button"
                class="btn-street h-9 w-9 shrink-0 bg-[var(--kr-surface-soft)] p-0 text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                :aria-label="t('common.close')"
                @click="closeProfileModModal"
              >
                <X class="h-4 w-4" />
              </button>
            </div>

            <p class="mt-2 font-mono text-xs font-bold text-[var(--tier-muted)] [overflow-wrap:anywhere]">
              {{ t('moderation.profileModModalTargetUser', { username: profileModTarget.user.username }) }}
            </p>

            <form class="mt-4 space-y-4" @submit.prevent="submitProfileModModal">
              <div>
                <label for="profile-mod-reason-input" class="mb-1.5 block font-mono text-xs font-bold uppercase text-[var(--tier-ink)]">
                  {{ isProfileModReasonRequired ? t('moderation.profileModReasonRequiredLabel') : t('moderation.profileModReasonOptionalLabel') }}
                </label>
                <textarea
                  id="profile-mod-reason-input"
                  v-model="profileModReason"
                  rows="3"
                  maxlength="280"
                  :required="isProfileModReasonRequired"
                  :placeholder="t('moderation.profileModReasonPlaceholder')"
                  class="input-street min-h-[96px] resize-y rounded-[20px] py-3"
                />
              </div>

              <div
                v-if="profileModError"
                class="rounded-[20px] border-2 border-[var(--kr-outline)] bg-[var(--kr-danger-bg)] p-3 text-xs font-bold text-[var(--tier-ink)] [overflow-wrap:anywhere]"
              >
                {{ profileModError }}
              </div>

              <div class="flex flex-wrap items-center justify-end gap-2.5 pt-2">
                <button
                  type="button"
                  :disabled="profileModSubmitting"
                  class="btn-street bg-[var(--kr-surface-soft)] px-4 py-2 text-xs text-[var(--tier-ink)]"
                  @click="closeProfileModModal"
                >
                  {{ t('common.cancel') }}
                </button>
                <button
                  type="submit"
                  :disabled="profileModSubmitting || (isProfileModReasonRequired && !profileModReason.trim())"
                  class="btn-street bg-[var(--kr-crimson)] px-5 py-2.5 text-xs text-white"
                >
                  {{
                    profileModSubmitting
                      ? t('moderation.profileModSubmitting')
                      : isProfileModReasonRequired
                        ? t('moderation.profileModConfirmLock')
                        : t('moderation.profileModConfirmClear')
                  }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </Transition>
    </Teleport>

    <!-- Visual Object Picker Modal -->
    <Teleport to="body">
      <Transition name="page-fade">
        <div
          v-if="pickerSlot"
          class="fixed inset-0 z-[90] flex items-center justify-center bg-[#040818]/65 p-4 backdrop-blur-sm overscroll-contain"
          role="dialog"
          aria-modal="true"
          :aria-label="pickerModalTitle"
          @click.self="closeItemPicker"
        >
          <div class="flex max-h-[90vh] w-full max-w-4xl flex-col overflow-hidden rounded-[24px] border-2 border-[var(--kr-outline)] bg-[var(--kr-surface)] shadow-[8px_8px_0px_var(--kr-shadow)]">
            <div class="flex items-center justify-between gap-3 border-b-2 border-[var(--kr-outline)] bg-[var(--kr-surface-soft)] px-5 py-4">
              <h3 class="font-display text-lg font-extrabold text-[var(--tier-ink)] sm:text-xl [overflow-wrap:anywhere]">
                {{ pickerModalTitle }}
              </h3>
              <button
                type="button"
                class="btn-street h-9 w-9 shrink-0 rounded-full bg-[var(--kr-surface)] p-0 text-[var(--tier-ink)] hover:bg-[var(--tier-accent)] hover:text-[var(--tier-contrast-ink)]"
                :aria-label="t('common.close')"
                @click="closeItemPicker"
              >
                <X class="h-4 w-4" />
              </button>
            </div>
            <div class="flex-1 overflow-y-auto p-4 sm:p-5">
              <ItemPicker
                :key="pickerSessionKey"
                :exclude-ids="pickerExcludeIds"
                :placeholder="pickerSearchPlaceholder"
                max-height-class="max-h-[54vh]"
                @select="onPickerSelect"
              />
            </div>
          </div>
        </div>
      </Transition>
    </Teleport>

    <ConfirmActionModal
      :open="confirmState.open"
      :title="confirmState.title"
      :message="confirmState.message"
      :confirm-label="confirmState.confirmLabel"
      :danger="confirmState.danger"
      :loading="confirmState.loading"
      @confirm="handleConfirmSubmit"
      @cancel="closeConfirm"
    />
  </section>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref } from 'vue';
import { ArrowRight, Check, FolderKanban, Lock, Pencil, Plus, Search, Trash2, X } from 'lucide-vue-next';
import api, { extractApiError, resolveMediaUrl } from '@/api/client';
import { authStore } from '@/store/authStore';
import { toast } from '@/store/toastStore';
import { formatDate, t, tp, translateSeededName } from '@/i18n';
import { isValidEntityId, safePathSegment } from '@/utils/urlSafety';
import { formatScore, getMetaTemplateOptions, getRankMeta, getRubricPresets } from '@/utils/ranking';
import { useScrollLock } from '@/composables/useScrollLock';
import ConfirmActionModal from '@/components/ConfirmActionModal.vue';
import ItemPicker from '@/components/ItemPicker.vue';
import StreetSelect from '@/components/StreetSelect.vue';
import GraffitiArt from '@/components/fx/GraffitiArt.vue';
import KineticText from '@/components/fx/KineticText.vue';

const activeTab = ref('registrations');

const inbox = reactive({
  counts: {
    reports: 0,
    auto_flags: 0,
    pending_categories: 0,
    pending_subcategories: 0,
    pending_registrations: 0,
    pending_edit_requests: 0,
  },
  reports: [],
  auto_flags: [],
  pending_categories: [],
  pending_subcategories: [],
});

const tabs = computed(() => [
  {
    id: 'registrations',
    label: t('moderation.tabRegistrations'),
    badge: inbox.counts.pending_registrations || 0,
  },
  {
    id: 'edit_requests',
    label: t('moderation.editRequests.tab'),
    badge: inbox.counts.pending_edit_requests || 0,
  },
  { id: 'inbox', label: t('moderation.tabInbox') },
  { id: 'items', label: t('moderation.tabItems') },
  { id: 'categories', label: t('moderation.tabCategories') },
  { id: 'users', label: t('moderation.tabUsers') },
  { id: 'audit', label: t('moderation.tabAudit') },
]);

const editRequestFilters = computed(() => [
  { value: 'pending', label: t('moderation.editRequests.filterPending') },
  { value: 'approved', label: t('moderation.editRequests.filterApproved') },
  { value: 'rejected', label: t('moderation.editRequests.filterRejected') },
  { value: 'all', label: t('moderation.editRequests.filterAll') },
]);

const registrationFilters = computed(() => [
  { value: 'pending', label: t('moderation.registrationsFilterPending') },
  { value: 'approved', label: t('moderation.registrationsFilterApproved') },
  { value: 'rejected', label: t('moderation.registrationsFilterRejected') },
]);

const roleOptions = computed(() => [
  { value: 'user', label: t('moderation.roleUser') },
  { value: 'moderator', label: t('moderation.roleMod') },
  { value: 'admin', label: t('moderation.roleAdmin') },
]);

const isAdmin = computed(() => authStore.user.value?.role === 'admin');

const registrations = ref([]);
const registrationFilter = ref('pending');
const loadingRegistrations = ref(false);
const processingRegistrationId = ref('');
const registrationStatusMsg = ref('');

const rejectTarget = ref(null);
const rejectReason = ref('');
const rejectSubmitting = ref(false);
const rejectError = ref('');

const editRequests = ref([]);
const editRequestFilter = ref('pending');
const loadingEditRequests = ref(false);
const processingEditRequestId = ref('');

const editRejectTarget = ref(null);
const editRejectComment = ref('');
const editRejectSubmitting = ref(false);
const editRejectError = ref('');

const users = ref([]);
const userQuery = ref('');
const auditLogs = ref([]);

const profileModTarget = ref(null);
const profileModReason = ref('');
const profileModSubmitting = ref(false);
const profileModError = ref('');
const profileModBusyKey = ref('');

const isProfileModReasonRequired = computed(() =>
  profileModTarget.value?.mode === 'lock_avatar' || profileModTarget.value?.mode === 'lock_bio'
);

const profileModModalTitle = computed(() => {
  const mode = profileModTarget.value?.mode;
  if (mode === 'clear_avatar') return t('moderation.profileModModalClearAvatarTitle');
  if (mode === 'clear_bio') return t('moderation.profileModModalClearBioTitle');
  if (mode === 'lock_avatar') return t('moderation.profileModModalLockAvatarTitle');
  if (mode === 'lock_bio') return t('moderation.profileModModalLockBioTitle');
  return '';
});

const mergeForm = reactive({ source_item_id: '', target_item_id: '', reason: '' });
const editForm = reactive({ item_id: '', title: '', description: '', subcategory_id: '', reason: '' });
const selectedEditItem = ref(null);
const mergeSourceItem = ref(null);
const mergeTargetItem = ref(null);
const pickerSlot = ref(null);
const pickerSessionKey = ref(0);

const confirmState = reactive({
  open: false,
  title: '',
  message: '',
  confirmLabel: '',
  danger: false,
  loading: false,
  onConfirm: null,
});

useScrollLock(() =>
  Boolean(
    rejectTarget.value ||
      editRejectTarget.value ||
      profileModTarget.value ||
      pickerSlot.value
  )
);

const pickerModalTitle = computed(() => {
  if (pickerSlot.value === 'merge_source') return t('moderation.pickerModalTitleDuplicate');
  if (pickerSlot.value === 'merge_target') return t('moderation.pickerModalTitlePrimary');
  return t('moderation.pickerModalTitleEdit');
});

const pickerSearchPlaceholder = computed(() => {
  if (pickerSlot.value === 'merge_source') return t('moderation.mergeSourcePlaceholder');
  if (pickerSlot.value === 'merge_target') return t('moderation.mergeTargetPlaceholder');
  return t('moderation.editItemIdPlaceholder');
});

const pickerExcludeIds = computed(() => {
  if (pickerSlot.value === 'merge_source' && mergeTargetItem.value?.id) {
    return [mergeTargetItem.value.id];
  }
  if (pickerSlot.value === 'merge_target' && mergeSourceItem.value?.id) {
    return [mergeSourceItem.value.id];
  }
  return [];
});

function openConfirm({ title, message, confirmLabel = '', danger = false, onConfirm }) {
  confirmState.title = title;
  confirmState.message = message;
  confirmState.confirmLabel = confirmLabel;
  confirmState.danger = danger;
  confirmState.loading = false;
  confirmState.onConfirm = onConfirm;
  confirmState.open = true;
}

function closeConfirm() {
  if (confirmState.loading) return;
  confirmState.open = false;
  confirmState.onConfirm = null;
}

async function handleConfirmSubmit() {
  if (!confirmState.onConfirm || confirmState.loading) return;
  confirmState.loading = true;
  try {
    await confirmState.onConfirm();
    confirmState.open = false;
    confirmState.onConfirm = null;
  } finally {
    confirmState.loading = false;
  }
}

function itemCoverUrl(it) {
  return resolveMediaUrl(it?.photo?.thumbnail_url || it?.photo?.url || '');
}

function itemSubcatLabel(it) {
  const cat = it?.category_name || it?.subcategory?.category?.name;
  const sub = it?.subcategory_name || it?.subcategory?.name;
  const parts = [];
  if (cat) parts.push(translateSeededName(cat));
  if (sub && sub !== cat) parts.push(translateSeededName(sub));
  return parts.join(' · ');
}

function itemHasRatings(it) {
  return (
    Number(it?.ratings_count || 0) > 0 ||
    (it?.item_kind === 'container' && Number(it?.children_rated_count || 0) > 0)
  );
}

function openItemPicker(slot) {
  pickerSlot.value = slot;
}

function closeItemPicker() {
  pickerSlot.value = null;
}

function clearPickedItem(slot) {
  if (slot === 'edit') {
    selectedEditItem.value = null;
    editForm.item_id = '';
    editForm.title = '';
    editForm.description = '';
    editForm.subcategory_id = '';
    editForm.reason = '';
  } else if (slot === 'merge_source') {
    mergeSourceItem.value = null;
    mergeForm.source_item_id = '';
  } else if (slot === 'merge_target') {
    mergeTargetItem.value = null;
    mergeForm.target_item_id = '';
  }
}

function onPickerSelect(picked) {
  if (!picked?.id) return;
  if (pickerSlot.value === 'edit') {
    selectedEditItem.value = picked;
    editForm.item_id = picked.id;
    editForm.title = picked.title || '';
    editForm.description = picked.description || '';
    editForm.subcategory_id = picked.subcategory_id || picked.subcategory?.id || '';
    editForm.reason = '';
  } else if (pickerSlot.value === 'merge_source') {
    mergeSourceItem.value = picked;
    mergeForm.source_item_id = picked.id;
  } else if (pickerSlot.value === 'merge_target') {
    mergeTargetItem.value = picked;
    mergeForm.target_item_id = picked.id;
  }
  pickerSlot.value = null;
}

function moderationActionLabel(action) {
  if (['approve', 'hide', 'delete', 'warn', 'dismiss'].includes(action)) {
    return t(`moderation.confirm.actions.${action}`);
  }
  return String(action || '');
}

function roleLabel(role) {
  const found = roleOptions.value.find((opt) => opt.value === role);
  return found ? found.label : String(role || '');
}
const allSubcategories = ref([]);
const subcategorySelectOptions = computed(() => [
  { value: '', label: t('moderation.editSubcatKeep') },
  ...allSubcategories.value.map((sub) => ({
    value: sub.id,
    label: `${translateSeededName(sub.categoryName)} → ${translateSeededName(sub.name)}`,
  })),
]);

const rubricPresetOptions = computed(() =>
  getRubricPresets().map((p) => ({
    value: p.id,
    label: `${p.title} (${p.badge})`,
  }))
);
const metaTemplateOptions = computed(() => getMetaTemplateOptions());

const categoriesList = ref([]);
const loadingCategories = ref(false);
const selectedCategoryId = ref('');
const editCatForm = reactive({
  name: '',
  rubric_preset: 'universal',
  meta_template: 'none',
});
const newCatForm = reactive({
  name: '',
  rubric_preset: 'universal',
  meta_template: 'none',
});
const categorySubcategories = ref([]);
const loadingCategorySubcats = ref(false);
const newSubcatName = ref('');
const editingSubcatId = ref('');
const editingSubcatName = ref('');

const selectedCategory = computed(
  () => categoriesList.value.find((cat) => cat.id === selectedCategoryId.value) || null
);

const categoryManageSelectOptions = computed(() =>
  categoriesList.value.map((cat) => ({
    value: cat.id,
    label: `${translateSeededName(cat.name)} (${tp('common.subcategories', cat.subcategories_count || 0)} · ${tp('common.items', cat.items_count || 0)})`,
  }))
);

const emptyRegistrationsText = computed(() => {
  if (registrationFilter.value === 'approved') return t('moderation.registrationsEmptyApproved');
  if (registrationFilter.value === 'rejected') return t('moderation.registrationsEmptyRejected');
  return t('moderation.registrationsEmptyPending');
});

const emptyEditRequestsText = computed(() => {
  if (editRequestFilter.value === 'approved') return t('moderation.editRequests.emptyApproved');
  if (editRequestFilter.value === 'rejected') return t('moderation.editRequests.emptyRejected');
  if (editRequestFilter.value === 'all') return t('moderation.editRequests.emptyAll');
  return t('moderation.editRequests.emptyPending');
});

function entityTypeLabel(type) {
  if (type === 'category' || type === 'subcategory' || type === 'item') {
    return t(`moderation.editRequests.entityType.${type}`);
  }
  return String(type || '');
}

function editRequestStatusLabel(status) {
  const norm = String(status || 'pending').toLowerCase();
  if (norm === 'pending' || norm === 'approved' || norm === 'rejected') {
    return t(`moderation.editRequests.status.${norm}`);
  }
  return norm;
}

function isNameChanged(req) {
  return Boolean(req?.proposed_name && req.proposed_name !== req?.current_name);
}

function isDescChanged(req) {
  return (
    req?.proposed_description !== null &&
    req?.proposed_description !== undefined &&
    req.proposed_description !== req?.current_description
  );
}

function isPhotoProposed(req) {
  return Boolean(req?.proposed_thumbnail_url || req?.proposed_photo_url);
}

function getApprovalStatus(entity) {
  const status = String(entity?.approval_status || entity?.status || 'approved').toLowerCase();
  if (status === 'pending' || status === 'approved' || status === 'rejected') {
    return status;
  }
  return 'approved';
}

function approvalBadgeClass(status) {
  if (status === 'pending') {
    return 'bg-[var(--tier-accent-soft)] text-[var(--tier-ink)]';
  }
  if (status === 'rejected') {
    return 'bg-[var(--kr-danger-bg)] text-[var(--kr-crimson-ink)]';
  }
  return 'bg-[var(--tier-accent)] text-[var(--tier-contrast-ink)]';
}

function formatDateTime(iso) {
  return formatDate(iso, {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

function resolveEmailNotificationMsg(data, actionType) {
  const emailFlag = data?.email_sent ?? data?.mail_sent ?? data?.notification_sent;
  if (emailFlag === true) {
    return actionType === 'approve'
      ? t('moderation.approveSuccessEmailSent')
      : t('moderation.rejectSuccessEmailSent');
  }
  if (emailFlag === false) {
    return actionType === 'approve'
      ? t('moderation.approveSuccessNoEmail')
      : t('moderation.rejectSuccessNoEmail');
  }
  return actionType === 'approve'
    ? t('moderation.approveSuccess')
    : t('moderation.rejectSuccess');
}

async function loadInbox() {
  try {
    const { data } = await api.get('/moderation/inbox');
    Object.assign(inbox, data);
    if (data?.counts) {
      inbox.counts = {
        reports: data.counts.reports || 0,
        auto_flags: data.counts.auto_flags || 0,
        pending_categories: data.counts.pending_categories || 0,
        pending_subcategories: data.counts.pending_subcategories || 0,
        pending_registrations: data.counts.pending_registrations || 0,
        pending_edit_requests: data.counts.pending_edit_requests || 0,
      };
    }
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.loadInboxErr')));
  }
}

async function loadRegistrations() {
  loadingRegistrations.value = true;
  try {
    const { data } = await api.get('/moderation/registrations', {
      params: { status: registrationFilter.value },
    });
    registrations.value = data?.registrations || data?.users || data?.items || [];
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.loadRegistrationsErr')));
  } finally {
    loadingRegistrations.value = false;
  }
}

function setRegistrationFilter(status) {
  if (registrationFilter.value === status) return;
  registrationFilter.value = status;
  registrationStatusMsg.value = '';
  loadRegistrations();
}

function approveUserAccount(user) {
  if (!user?.id || processingRegistrationId.value) return;
  openConfirm({
    title: t('moderation.confirm.approveUserTitle'),
    message: t('moderation.confirm.approveUserMsg', { username: user.username }),
    confirmLabel: t('moderation.approveAccountBtn'),
    onConfirm: () => executeApproveUserAccount(user),
  });
}

async function executeApproveUserAccount(user) {
  if (!user?.id || processingRegistrationId.value) return;
  processingRegistrationId.value = user.id;
  try {
    const { data } = await api.post(`/moderation/users/${safePathSegment(user.id)}/approve`);
    const msg = resolveEmailNotificationMsg(data, 'approve');
    if ((data?.email_sent ?? data?.mail_sent ?? data?.notification_sent) === false) {
      toast.info(msg);
    } else {
      toast.success(msg);
    }
    registrationStatusMsg.value = msg;
    if ('approval_status' in user) {
      user.approval_status = data?.approval_status || 'approved';
    }
    await Promise.all([
      loadInbox(),
      activeTab.value === 'registrations' ? loadRegistrations() : Promise.resolve(),
      activeTab.value === 'users' ? loadUsers() : Promise.resolve(),
    ]);
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.approveFailed')));
  } finally {
    processingRegistrationId.value = '';
  }
}

function openRejectModal(reg) {
  rejectTarget.value = reg;
  rejectReason.value = '';
  rejectError.value = '';
}

function closeRejectModal() {
  if (rejectSubmitting.value) return;
  rejectTarget.value = null;
  rejectReason.value = '';
  rejectError.value = '';
}

async function submitRejectRegistration() {
  if (!rejectTarget.value || rejectSubmitting.value) return;
  const trimmed = rejectReason.value.trim();
  if (trimmed.length < 5) return;

  rejectSubmitting.value = true;
  rejectError.value = '';
  try {
    const targetId = rejectTarget.value.id;
    const { data } = await api.post(`/moderation/users/${safePathSegment(targetId)}/reject`, {
      reason: trimmed,
    });
    const msg = resolveEmailNotificationMsg(data, 'reject');
    if ((data?.email_sent ?? data?.mail_sent ?? data?.notification_sent) === false) {
      toast.info(msg);
    } else {
      toast.success(msg);
    }
    registrationStatusMsg.value = msg;
    rejectTarget.value = null;
    rejectReason.value = '';
    await Promise.all([loadInbox(), loadRegistrations()]);
  } catch (err) {
    rejectError.value = extractApiError(err, t('moderation.rejectFailed'));
  } finally {
    rejectSubmitting.value = false;
  }
}

async function loadUsers() {
  try {
    const { data } = await api.get('/moderation/users', {
      params: userQuery.value ? { q: userQuery.value } : {},
    });
    users.value = data.users || [];
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.loadUsersErr')));
  }
}

async function loadAudit() {
  try {
    const { data } = await api.get('/moderation/audit-logs');
    auditLogs.value = data.logs || [];
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.loadAuditErr')));
  }
}

async function loadSubcategories() {
  try {
    const { data: cats } = await api.get('/categories');
    const catList = Array.isArray(cats) ? cats : [];
    const details = await Promise.all(
      catList.map((cat) =>
        api
          .get(`/categories/${safePathSegment(cat.id)}`)
          .then((res) => ({
            catName: cat.name,
            subs: Array.isArray(res.data?.subcategories) ? res.data.subcategories : [],
          }))
          .catch(() => ({ catName: cat.name, subs: [] }))
      )
    );
    const collected = [];
    for (const { catName, subs } of details) {
      for (const sub of subs) {
        collected.push({
          id: sub.id,
          name: sub.name,
          categoryName: catName,
        });
      }
    }
    allSubcategories.value = collected;
  } catch {
    allSubcategories.value = [];
  }
}

async function loadEditRequests() {
  loadingEditRequests.value = true;
  try {
    const { data } = await api.get('/moderation/edit-requests', {
      params: { status: editRequestFilter.value },
    });
    editRequests.value = Array.isArray(data) ? data : data?.edit_requests || data?.items || [];
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.editRequests.loadErr')));
  } finally {
    loadingEditRequests.value = false;
  }
}

function setEditRequestFilter(status) {
  if (editRequestFilter.value === status) return;
  editRequestFilter.value = status;
  loadEditRequests();
}

function approveEditRequest(req) {
  if (!req?.id || processingEditRequestId.value) return;
  const targetName = req.proposed_name || req.current_name || entityTypeLabel(req.entity_type);
  openConfirm({
    title: t('moderation.confirm.approveEditTitle'),
    message: t('moderation.confirm.approveEditMsg', {
      name: targetName,
      username: req.requester_username || t('common.anonymous'),
    }),
    confirmLabel: t('moderation.actionApprove'),
    onConfirm: () => executeApproveEditRequest(req),
  });
}

async function executeApproveEditRequest(req) {
  if (!req?.id || processingEditRequestId.value) return;
  processingEditRequestId.value = req.id;
  try {
    await api.post(`/moderation/edit-requests/${safePathSegment(req.id)}/approve`);
    toast.success(t('moderation.editRequests.approveSuccess'));
    await Promise.all([loadInbox(), loadEditRequests()]);
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.editRequests.approveFailed')));
  } finally {
    processingEditRequestId.value = '';
  }
}

function openEditRejectModal(req) {
  editRejectTarget.value = req;
  editRejectComment.value = '';
  editRejectError.value = '';
}

function closeEditRejectModal() {
  if (editRejectSubmitting.value) return;
  editRejectTarget.value = null;
  editRejectComment.value = '';
  editRejectError.value = '';
}

async function submitRejectEditRequest() {
  if (!editRejectTarget.value || editRejectSubmitting.value) return;
  const trimmed = editRejectComment.value.trim();
  if (trimmed.length < 3) return;

  editRejectSubmitting.value = true;
  editRejectError.value = '';
  try {
    const targetId = editRejectTarget.value.id;
    await api.post(`/moderation/edit-requests/${safePathSegment(targetId)}/reject`, {
      comment: trimmed,
    });
    toast.success(t('moderation.editRequests.rejectSuccess'));
    editRejectTarget.value = null;
    editRejectComment.value = '';
    await Promise.all([loadInbox(), loadEditRequests()]);
  } catch (err) {
    editRejectError.value = extractApiError(err, t('moderation.editRequests.rejectFailed'));
  } finally {
    editRejectSubmitting.value = false;
  }
}

function switchTab(id) {
  activeTab.value = id;
  if (id === 'registrations') {
    loadInbox();
    loadRegistrations();
  } else if (id === 'edit_requests') {
    loadInbox();
    loadEditRequests();
  } else if (id === 'inbox') {
    loadInbox();
  } else if (id === 'items') {
    loadSubcategories();
  } else if (id === 'categories') {
    loadCategoriesTab();
  } else if (id === 'users') {
    loadUsers();
  } else if (id === 'audit') {
    loadAudit();
  }
}

function syncEditCatForm(cat) {
  editCatForm.name = String(cat?.name || '');
  editCatForm.rubric_preset = String(cat?.rubric_preset || 'universal');
  editCatForm.meta_template = String(cat?.meta_template || 'none');
}

async function loadCategorySubcategories(catId) {
  if (!catId) {
    categorySubcategories.value = [];
    return;
  }
  loadingCategorySubcats.value = true;
  try {
    const { data } = await api.get(`/categories/${safePathSegment(catId)}/subcategories`);
    categorySubcategories.value = Array.isArray(data) ? data : [];
  } catch (err) {
    categorySubcategories.value = [];
    toast.error(extractApiError(err, t('moderation.categories.loadErr')));
  } finally {
    loadingCategorySubcats.value = false;
  }
}

async function loadCategoriesTab(preferId = '') {
  loadingCategories.value = true;
  try {
    const { data } = await api.get('/categories');
    categoriesList.value = Array.isArray(data) ? data : [];
    const targetId = preferId || selectedCategoryId.value;
    if (targetId && categoriesList.value.some((cat) => cat.id === targetId)) {
      selectedCategoryId.value = targetId;
    } else {
      selectedCategoryId.value = categoriesList.value[0]?.id || '';
    }
    syncEditCatForm(selectedCategory.value);
    if (selectedCategoryId.value) {
      await loadCategorySubcategories(selectedCategoryId.value);
    } else {
      categorySubcategories.value = [];
    }
  } catch (err) {
    categoriesList.value = [];
    toast.error(extractApiError(err, t('moderation.categories.loadErr')));
  } finally {
    loadingCategories.value = false;
  }
}

function onSelectCategory(catId) {
  selectedCategoryId.value = catId || '';
  editingSubcatId.value = '';
  editingSubcatName.value = '';
  syncEditCatForm(selectedCategory.value);
  loadCategorySubcategories(selectedCategoryId.value);
}

function submitSaveCategory() {
  if (!selectedCategory.value?.id) return;
  const cleanName = editCatForm.name.trim();
  if (cleanName.length < 2 || cleanName.length > 120) {
    toast.error(t('moderation.categories.nameMinErr'));
    return;
  }
  openConfirm({
    title: t('moderation.confirm.saveCategoryTitle'),
    message: t('moderation.confirm.saveCategoryMsg', { name: cleanName }),
    confirmLabel: t('moderation.categories.saveCategoryBtn'),
    onConfirm: () => executeSaveCategory(selectedCategory.value.id, cleanName),
  });
}

async function executeSaveCategory(catId, cleanName) {
  try {
    await api.patch(`/categories/${safePathSegment(catId)}`, {
      name: cleanName,
      rubric_preset: editCatForm.rubric_preset,
      meta_template: editCatForm.meta_template,
    });
    toast.success(t('moderation.categories.categorySaved'));
    await Promise.all([loadCategoriesTab(catId), loadSubcategories()]);
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.categories.categorySaveErr')));
  }
}

function requestDeleteCategory() {
  const cat = selectedCategory.value;
  if (!cat?.id) return;
  openConfirm({
    title: t('moderation.confirm.deleteCategoryTitle'),
    message: t('moderation.confirm.deleteCategoryMsg', {
      name: translateSeededName(cat.name),
      subs: cat.subcategories_count || 0,
      items: cat.items_count || 0,
    }),
    confirmLabel: t('moderation.categories.deleteCategoryBtn'),
    danger: true,
    onConfirm: () => executeDeleteCategory(cat.id),
  });
}

async function executeDeleteCategory(catId) {
  try {
    await api.delete(`/categories/${safePathSegment(catId)}`);
    toast.success(t('moderation.categories.categoryDeleted'));
    selectedCategoryId.value = '';
    categorySubcategories.value = [];
    editingSubcatId.value = '';
    editingSubcatName.value = '';
    await Promise.all([loadCategoriesTab(), loadSubcategories(), loadInbox()]);
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.categories.categoryDeleteErr')));
  }
}

function submitCreateCategory() {
  const cleanName = newCatForm.name.trim();
  if (cleanName.length < 2 || cleanName.length > 120) {
    toast.error(t('moderation.categories.nameMinErr'));
    return;
  }
  openConfirm({
    title: t('moderation.confirm.createCategoryTitle'),
    message: t('moderation.confirm.createCategoryMsg', { name: cleanName }),
    confirmLabel: t('moderation.categories.createBtn'),
    onConfirm: () => executeCreateCategory(cleanName),
  });
}

async function executeCreateCategory(cleanName) {
  try {
    const { data } = await api.post('/categories', {
      name: cleanName,
      rubric_preset: newCatForm.rubric_preset,
      meta_template: newCatForm.meta_template,
    });
    toast.success(t('moderation.categories.categoryCreated', { name: data?.name || cleanName }));
    newCatForm.name = '';
    newCatForm.rubric_preset = 'universal';
    newCatForm.meta_template = 'none';
    await Promise.all([loadCategoriesTab(data?.id || ''), loadSubcategories()]);
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.categories.categoryCreateErr')));
  }
}

function submitAddSubcategory() {
  const cat = selectedCategory.value;
  if (!cat?.id) return;
  const cleanName = newSubcatName.value.trim();
  if (cleanName.length < 2 || cleanName.length > 120) {
    toast.error(t('moderation.categories.nameMinErr'));
    return;
  }
  openConfirm({
    title: t('moderation.confirm.addSubcategoryTitle'),
    message: t('moderation.confirm.addSubcategoryMsg', {
      name: cleanName,
      category: translateSeededName(cat.name),
    }),
    confirmLabel: t('moderation.categories.addSubcategoryBtn'),
    onConfirm: () => executeAddSubcategory(cat.id, cleanName),
  });
}

async function executeAddSubcategory(catId, cleanName) {
  try {
    await api.post('/subcategories', {
      name: cleanName,
      category_id: catId,
    });
    toast.success(t('moderation.categories.subcategoryAdded', { name: cleanName }));
    newSubcatName.value = '';
    await Promise.all([
      loadCategorySubcategories(catId),
      loadCategoriesTab(catId),
      loadSubcategories(),
    ]);
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.categories.subcategoryAddErr')));
  }
}

function startRenameSubcat(sub) {
  editingSubcatId.value = sub.id;
  editingSubcatName.value = String(sub.name || '');
}

function cancelRenameSubcat() {
  editingSubcatId.value = '';
  editingSubcatName.value = '';
}

function submitRenameSubcat(sub) {
  const cleanName = editingSubcatName.value.trim();
  if (cleanName.length < 2 || cleanName.length > 120) {
    toast.error(t('moderation.categories.nameMinErr'));
    return;
  }
  if (cleanName === String(sub.name || '').trim()) {
    cancelRenameSubcat();
    return;
  }
  openConfirm({
    title: t('moderation.confirm.renameSubcategoryTitle'),
    message: t('moderation.confirm.renameSubcategoryMsg', {
      from: sub.name,
      to: cleanName,
    }),
    confirmLabel: t('common.save'),
    onConfirm: () => executeRenameSubcat(sub, cleanName),
  });
}

async function executeRenameSubcat(sub, cleanName) {
  try {
    await api.patch(`/subcategories/${safePathSegment(sub.id)}`, {
      name: cleanName,
    });
    toast.success(t('moderation.categories.subcategoryRenamed'));
    cancelRenameSubcat();
    await Promise.all([
      loadCategorySubcategories(selectedCategoryId.value),
      loadCategoriesTab(selectedCategoryId.value),
      loadSubcategories(),
    ]);
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.categories.subcategoryRenameErr')));
  }
}

function requestDeleteSubcat(sub) {
  openConfirm({
    title: t('moderation.confirm.deleteSubcategoryTitle'),
    message: t('moderation.confirm.deleteSubcategoryMsg', {
      name: translateSeededName(sub.name),
      items: sub.items_count || 0,
    }),
    confirmLabel: t('common.delete'),
    danger: true,
    onConfirm: () => executeDeleteSubcat(sub.id),
  });
}

async function executeDeleteSubcat(subId) {
  try {
    await api.delete(`/subcategories/${safePathSegment(subId)}`);
    toast.success(t('moderation.categories.subcategoryDeleted'));
    if (editingSubcatId.value === subId) {
      cancelRenameSubcat();
    }
    await Promise.all([
      loadCategorySubcategories(selectedCategoryId.value),
      loadCategoriesTab(selectedCategoryId.value),
      loadSubcategories(),
      loadInbox(),
    ]);
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.categories.subcategoryDeleteErr')));
  }
}

function reportAction(report, action) {
  if (!report?.id) return;
  const label = moderationActionLabel(action);
  openConfirm({
    title: t('moderation.confirm.reportTitle'),
    message: t('moderation.confirm.reportMsg', {
      action: label,
      target: report.target_preview || report.target_id,
    }),
    confirmLabel: label,
    danger: action === 'delete' || action === 'warn',
    onConfirm: () => executeReportAction(report.id, action),
  });
}

async function executeReportAction(id, action) {
  try {
    await api.post(`/moderation/reports/${safePathSegment(id)}/action`, { action });
    toast.success(t('moderation.actionDone'));
    loadInbox();
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.actionFailed')));
  }
}

function flagAction(flag, action) {
  if (!flag?.id) return;
  const label = moderationActionLabel(action);
  openConfirm({
    title: t('moderation.confirm.flagTitle'),
    message: t('moderation.confirm.flagMsg', {
      action: label,
      target: flag.target_preview || flag.target_id,
    }),
    confirmLabel: label,
    danger: action === 'delete',
    onConfirm: () => executeFlagAction(flag.id, action),
  });
}

async function executeFlagAction(id, action) {
  try {
    await api.post(`/moderation/flags/${safePathSegment(id)}/action`, { action });
    toast.success(t('moderation.flagHandled'));
    loadInbox();
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.flagFailed')));
  }
}

function submitMerge() {
  if (!mergeSourceItem.value?.id || !mergeTargetItem.value?.id) {
    toast.error(t('moderation.selectBothMergeItems'));
    return;
  }
  if (mergeSourceItem.value.id === mergeTargetItem.value.id) {
    toast.error(t('moderation.selectDifferentMergeItems'));
    return;
  }
  openConfirm({
    title: t('moderation.confirm.mergeTitle'),
    message: t('moderation.confirm.mergeMsg', {
      source: mergeSourceItem.value.title,
      target: mergeTargetItem.value.title,
    }),
    confirmLabel: t('moderation.mergeBtn'),
    danger: true,
    onConfirm: () => executeMerge(),
  });
}

async function executeMerge() {
  const sourceId = mergeSourceItem.value?.id;
  const targetId = mergeTargetItem.value?.id;
  if (!sourceId || !targetId) return;
  try {
    const { data } = await api.post('/moderation/items/merge', {
      source_item_id: sourceId,
      target_item_id: targetId,
      reason: mergeForm.reason || null,
    });
    toast.success(t('moderation.mergeSuccess', { count: data.moved_ratings }));
    if (selectedEditItem.value?.id === sourceId) {
      clearPickedItem('edit');
    }
    mergeSourceItem.value = null;
    mergeTargetItem.value = null;
    mergeForm.source_item_id = '';
    mergeForm.target_item_id = '';
    mergeForm.reason = '';
    pickerSessionKey.value += 1;
    loadInbox();
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.mergeFailed')));
  }
}

function submitItemEdit() {
  if (!selectedEditItem.value?.id) {
    toast.error(t('moderation.selectEditItemRequired'));
    return;
  }
  const subcatId = String(editForm.subcategory_id || '').trim();
  if (subcatId && !isValidEntityId(subcatId)) {
    toast.error(t('moderation.itemUpdateFailed'));
    return;
  }
  openConfirm({
    title: t('moderation.confirm.editItemTitle'),
    message: t('moderation.confirm.editItemMsg', { title: selectedEditItem.value.title }),
    confirmLabel: t('moderation.editSaveBtn'),
    onConfirm: () => executeItemEdit(),
  });
}

async function executeItemEdit() {
  const itemId = selectedEditItem.value?.id;
  if (!itemId) return;
  const subcatId = String(editForm.subcategory_id || '').trim();
  try {
    const fd = new FormData();
    if (editForm.title) fd.append('title', editForm.title);
    if (editForm.description && editForm.description.trim()) {
      fd.append('description', editForm.description.trim());
    }
    if (subcatId) fd.append('subcategory_id', subcatId);
    if (editForm.reason) fd.append('reason', editForm.reason);
    const { data } = await api.patch(`/moderation/items/${safePathSegment(itemId)}`, fd);
    toast.success(t('moderation.itemUpdated'));
    if (data?.id) {
      selectedEditItem.value = data;
      editForm.title = data.title || '';
      editForm.description = data.description || '';
      editForm.subcategory_id = data.subcategory_id || data.subcategory?.id || '';
      editForm.reason = '';
      if (mergeSourceItem.value?.id === data.id) mergeSourceItem.value = data;
      if (mergeTargetItem.value?.id === data.id) mergeTargetItem.value = data;
    }
    pickerSessionKey.value += 1;
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.itemUpdateFailed')));
  }
}

function deleteItemPermanently() {
  if (!selectedEditItem.value?.id) {
    toast.error(t('moderation.selectEditItemRequired'));
    return;
  }
  openConfirm({
    title: t('moderation.confirm.deleteItemTitle'),
    message: t('moderation.confirm.deleteItemMsg', {
      title: selectedEditItem.value.title,
      count: Number(selectedEditItem.value.ratings_count || 0),
    }),
    confirmLabel: t('moderation.deleteItemBtn'),
    danger: true,
    onConfirm: () => executeDeleteItem(),
  });
}

async function executeDeleteItem() {
  const itemId = selectedEditItem.value?.id;
  if (!itemId) return;
  try {
    const { data } = await api.delete(`/items/${safePathSegment(itemId)}`);
    toast.success(t('moderation.deleteItemSuccess', { count: data?.deleted_ratings_count ?? 0 }));
    clearPickedItem('edit');
    if (mergeSourceItem.value?.id === itemId) clearPickedItem('merge_source');
    if (mergeTargetItem.value?.id === itemId) clearPickedItem('merge_target');
    pickerSessionKey.value += 1;
    loadInbox();
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.deleteItemFailed')));
  }
}

function toggleShadowban(u) {
  const enabling = !u.is_shadowbanned;
  openConfirm({
    title: enabling ? t('moderation.confirm.shadowbanTitle') : t('moderation.confirm.unshadowbanTitle'),
    message: enabling
      ? t('moderation.confirm.shadowbanMsg', { username: u.username })
      : t('moderation.confirm.unshadowbanMsg', { username: u.username }),
    confirmLabel: enabling ? t('moderation.shadowban') : t('moderation.unshadowban'),
    danger: enabling,
    onConfirm: () => executeToggleShadowban(u),
  });
}

async function executeToggleShadowban(u) {
  try {
    const { data } = await api.post(`/moderation/users/${safePathSegment(u.id)}/shadowban`, {
      enabled: !u.is_shadowbanned,
      reason: 'Moderation panel action',
    });
    u.is_shadowbanned = data.is_shadowbanned;
    toast.success(data.is_shadowbanned ? t('moderation.shadowbanOn') : t('moderation.shadowbanOff'));
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.genericError')));
  }
}

function freezeUser(u, days) {
  const freezing = days > 0;
  openConfirm({
    title: freezing ? t('moderation.confirm.freezeTitle') : t('moderation.confirm.unfreezeTitle'),
    message: freezing
      ? t('moderation.confirm.freezeMsg', { username: u.username })
      : t('moderation.confirm.unfreezeMsg', { username: u.username }),
    confirmLabel: freezing ? t('moderation.freeze7d') : t('moderation.unfreeze'),
    danger: freezing,
    onConfirm: () => executeFreezeUser(u, days),
  });
}

async function executeFreezeUser(u, days) {
  try {
    const { data } = await api.post(`/moderation/users/${safePathSegment(u.id)}/freeze`, {
      days,
      reason: days > 0 ? 'Temporary posting restriction' : null,
    });
    u.frozen_until = data.frozen_until;
    toast.success(days > 0 ? t('moderation.freezeOn', { days }) : t('moderation.freezeOff'));
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.genericError')));
  }
}

function warnUser(u) {
  openConfirm({
    title: t('moderation.confirm.warnTitle'),
    message: t('moderation.confirm.warnMsg', { username: u.username }),
    confirmLabel: t('moderation.warnBtn'),
    danger: true,
    onConfirm: () => executeWarnUser(u),
  });
}

async function executeWarnUser(u) {
  try {
    const { data } = await api.post(`/moderation/users/${safePathSegment(u.id)}/warn`, {
      reason: 'Community guidelines violation',
    });
    u.warnings_count = data.warnings_count;
    toast.success(t('moderation.warnSent'));
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.genericError')));
  }
}

function changeRole(u, role) {
  if (!role || role === u.role) return;
  openConfirm({
    title: t('moderation.confirm.roleTitle'),
    message: t('moderation.confirm.roleMsg', {
      username: u.username,
      from: roleLabel(u.role),
      to: roleLabel(role),
    }),
    confirmLabel: t('common.confirm'),
    onConfirm: () => executeChangeRole(u, role),
  });
}

async function executeChangeRole(u, role) {
  try {
    const { data } = await api.patch(`/moderation/users/${safePathSegment(u.id)}/role`, {
      role,
      reason: 'Admin role update',
    });
    u.role = data.role;
    toast.success(t('moderation.roleChanged', { role: data.role }));
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.roleChangeFailed')));
  }
}

function canModerateUser(u) {
  const me = authStore.user.value;
  if (!u || !me || u.id === me.id) return false;
  if (isAdmin.value) return true;
  return u.role !== 'admin' && u.role !== 'moderator';
}

function openProfileModModal(u, mode) {
  profileModTarget.value = { user: u, mode };
  profileModReason.value = '';
  profileModError.value = '';
}

function closeProfileModModal() {
  if (profileModSubmitting.value) return;
  profileModTarget.value = null;
  profileModReason.value = '';
  profileModError.value = '';
}

async function submitProfileModModal() {
  if (!profileModTarget.value || profileModSubmitting.value) return;
  const { user: u, mode } = profileModTarget.value;
  const cleanReason = profileModReason.value.trim();

  if ((mode === 'lock_avatar' || mode === 'lock_bio') && !cleanReason) {
    profileModError.value = t('moderation.profileModReasonRequiredErr');
    return;
  }

  profileModSubmitting.value = true;
  profileModError.value = '';
  try {
    const uid = safePathSegment(u.id);
    if (mode === 'clear_avatar') {
      const { data } = await api.post(`/moderation/users/${uid}/avatar/clear`, {
        reason: cleanReason || null,
      });
      u.avatar_url = data.avatar_url ?? null;
      toast.success(t('moderation.avatarCleared'));
    } else if (mode === 'clear_bio') {
      const { data } = await api.post(`/moderation/users/${uid}/bio/clear`, {
        reason: cleanReason || null,
      });
      u.bio = data.bio ?? null;
      toast.success(t('moderation.bioCleared'));
    } else if (mode === 'lock_avatar') {
      const { data } = await api.post(`/moderation/users/${uid}/avatar/lock`, {
        locked: true,
        reason: cleanReason,
      });
      u.avatar_locked = Boolean(data.avatar_locked);
      u.avatar_lock_reason = data.avatar_lock_reason ?? cleanReason;
      toast.success(t('moderation.avatarLockedToast'));
    } else if (mode === 'lock_bio') {
      const { data } = await api.post(`/moderation/users/${uid}/bio/lock`, {
        locked: true,
        reason: cleanReason,
      });
      u.bio_locked = Boolean(data.bio_locked);
      u.bio_lock_reason = data.bio_lock_reason ?? cleanReason;
      toast.success(t('moderation.bioLockedToast'));
    }
    profileModTarget.value = null;
    profileModReason.value = '';
  } catch (err) {
    profileModError.value = extractApiError(err, t('moderation.genericError'));
  } finally {
    profileModSubmitting.value = false;
  }
}

function unlockUserProfileField(u, field) {
  const busyKey = `${u.id}:${field}`;
  if (profileModBusyKey.value === busyKey) return;
  openConfirm({
    title:
      field === 'avatar'
        ? t('moderation.confirm.unlockAvatarTitle')
        : t('moderation.confirm.unlockBioTitle'),
    message:
      field === 'avatar'
        ? t('moderation.confirm.unlockAvatarMsg', { username: u.username })
        : t('moderation.confirm.unlockBioMsg', { username: u.username }),
    confirmLabel:
      field === 'avatar'
        ? t('moderation.unlockAvatarBtn')
        : t('moderation.unlockBioBtn'),
    onConfirm: () => executeUnlockUserProfileField(u, field),
  });
}

async function executeUnlockUserProfileField(u, field) {
  const busyKey = `${u.id}:${field}`;
  if (profileModBusyKey.value === busyKey) return;
  profileModBusyKey.value = busyKey;
  try {
    const { data } = await api.post(`/moderation/users/${safePathSegment(u.id)}/${field}/lock`, {
      locked: false,
      reason: null,
    });
    if (field === 'avatar') {
      u.avatar_locked = Boolean(data.avatar_locked);
      u.avatar_lock_reason = data.avatar_lock_reason ?? null;
      toast.success(t('moderation.avatarUnlockedToast'));
    } else {
      u.bio_locked = Boolean(data.bio_locked);
      u.bio_lock_reason = data.bio_lock_reason ?? null;
      toast.success(t('moderation.bioUnlockedToast'));
    }
  } catch (err) {
    toast.error(extractApiError(err, t('moderation.genericError')));
  } finally {
    if (profileModBusyKey.value === busyKey) {
      profileModBusyKey.value = '';
    }
  }
}

function onRejectModalKeydown(e) {
  if (e.key === 'Escape') {
    if (confirmState.open) return;
    if (pickerSlot.value) closeItemPicker();
    if (rejectTarget.value) closeRejectModal();
    if (editRejectTarget.value) closeEditRejectModal();
    if (profileModTarget.value) closeProfileModModal();
  }
}

onMounted(() => {
  window.addEventListener('keydown', onRejectModalKeydown);
  loadInbox();
  loadRegistrations();
});

onUnmounted(() => {
  window.removeEventListener('keydown', onRejectModalKeydown);
});
</script>
