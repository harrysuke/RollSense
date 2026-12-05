<script setup lang="ts">
import { Check, ExternalLink, FileClock, LockKeyhole, ShieldCheck, X } from 'lucide-vue-next'
import { humanize } from '~/composables/format'

useHead({ title: 'Review queue' })

const api = useApi()
const { user, can } = useAuth()
const { data: me } = await useApiFetch<{ user: any }>('/v1/auth/me')
if (me.value?.user) user.value = me.value.user

const allowed = computed(() => can('MODERATOR', 'ADMIN'))
const { data: queue, refresh, error } = await useApiFetch<{ queue: any[]; total: number }>('/v1/moderation/queue', {
  immediate: false,
  default: () => ({ queue: [], total: 0 }),
})
if (allowed.value) await refresh()

const reason = ref<Record<string, string>>({})
const busy = ref<string | null>(null)
const feedback = ref('')

function pretty(value: string | null | undefined) {
  try {
    return JSON.stringify(JSON.parse(value || '{}'), null, 2)
  } catch {
    return value || '{}'
  }
}

async function decide(id: string, action: 'approve' | 'reject') {
  busy.value = id
  feedback.value = ''
  try {
    await api(`/v1/moderation/${encodeURIComponent(id)}/${action}`, {
      method: 'POST',
      body: { reason: reason.value[id] || '' },
    })
    feedback.value = `${id} was ${action === 'approve' ? 'approved and promoted' : 'rejected'}.`
    await refresh()
  } catch (err: any) {
    feedback.value = err?.data?.error?.message || 'The decision could not be saved.'
  } finally {
    busy.value = null
  }
}
</script>

<template>
  <div class="mx-auto max-w-6xl px-4 py-10 sm:px-6 lg:px-8">
    <p class="text-xs font-bold uppercase tracking-widest text-brand-600">Provenance gate</p>
    <h1 class="section-title mt-2">Review queue</h1>
    <p class="mt-2 max-w-2xl text-sm leading-7 text-ink-500">
      Untrusted claims and community contributions wait here until a moderator approves or rejects them. Decisions are audited.
    </p>

    <div v-if="!allowed" class="card mt-8 flex flex-col items-center px-6 py-14 text-center">
      <LockKeyhole :size="30" class="text-ink-400" />
      <h2 class="mt-4 font-display text-xl font-bold text-ink-900">Moderator role required</h2>
      <p class="mt-2 max-w-md text-sm text-ink-500">Use the header sign-in menu and choose <strong>Moderator</strong> or <strong>Admin</strong> to view this queue.</p>
    </div>

    <template v-else>
      <div class="mt-8 flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-emerald-200 bg-emerald-50 px-5 py-4">
        <div class="flex items-center gap-2 text-sm font-semibold text-emerald-800">
          <ShieldCheck :size="18" /> Signed in as {{ user?.display_name }} ({{ user?.role }})
        </div>
        <span class="badge bg-white text-emerald-700">{{ queue?.total || 0 }} awaiting review</span>
      </div>

      <div v-if="feedback" class="mt-4 rounded-xl border border-brand-200 bg-brand-50 px-4 py-3 text-sm text-brand-800">{{ feedback }}</div>
      <div v-if="error" class="mt-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">Could not load the review queue.</div>

      <div v-if="!queue?.queue?.length" class="card mt-6 grid place-items-center px-6 py-16 text-center">
        <FileClock :size="28" class="text-emerald-500" />
        <h2 class="mt-4 font-display text-lg font-bold text-ink-900">Queue is clear</h2>
        <p class="mt-2 text-sm text-ink-500">No claims or contributions are waiting for a decision.</p>
      </div>

      <div v-else class="mt-6 space-y-4">
        <article v-for="item in queue.queue" :key="item.id" class="card overflow-hidden">
          <div class="flex flex-wrap items-center gap-2 border-b border-ink-100 bg-ink-50/60 px-5 py-3">
            <span class="badge" :class="item.type === 'CLAIM' ? 'bg-violet-100 text-violet-700' : 'bg-sky-100 text-sky-700'">{{ item.type }}</span>
            <span class="text-xs font-bold text-ink-800">{{ item.id }}</span>
            <span class="badge bg-white text-ink-600">{{ humanize(item.field) }}</span>
            <span class="ml-auto text-xs text-ink-500">confidence {{ Math.round((item.confidence || 0) * 100) }}%</span>
          </div>

          <div class="grid gap-5 px-5 py-5 md:grid-cols-[1fr_260px]">
            <div>
              <div class="flex flex-wrap gap-2 text-xs text-ink-500">
                <span v-if="item.entity_type">Entity: <strong class="text-ink-700">{{ humanize(item.entity_type) }}</strong></span>
                <span v-if="item.entity_id">· {{ item.entity_id }}</span>
                <span v-if="item.submitter">· from {{ item.submitter }}</span>
                <span>· {{ item.extracted_by }}</span>
              </div>
              <pre class="thin-scroll mt-3 max-h-60 overflow-auto rounded-xl border border-ink-200 bg-ink-900 p-4 text-[11px] leading-5 text-emerald-200 dark:bg-slate-950 dark:text-emerald-300">{{ pretty(item.value_json) }}</pre>
              <p v-if="item.note" class="mt-3 text-sm text-ink-600"><strong class="text-ink-800">Note:</strong> {{ item.note }}</p>
            </div>

            <aside class="space-y-3">
              <div class="rounded-xl border border-ink-200 px-3 py-2.5">
                <p class="text-[11px] font-bold uppercase tracking-wider text-ink-400">Source</p>
                <p class="mt-1 text-xs font-semibold text-ink-800">{{ item.source?.title || 'Unknown' }}</p>
                <p class="mt-0.5 text-[11px] text-ink-500">{{ item.source?.kind }}</p>
                <a v-if="item.source?.url" :href="item.source.url" target="_blank" rel="noopener" class="mt-1 inline-flex items-center gap-1 text-[11px] font-semibold text-brand-700 hover:underline">
                  Open source <ExternalLink :size="11" />
                </a>
              </div>
              <div>
                <label class="label">Decision note</label>
                <input v-model="reason[item.id]" class="input" placeholder="Optional rationale" />
              </div>
              <div class="flex gap-2">
                <button class="btn-primary flex-1" :disabled="busy === item.id" @click="decide(item.id, 'approve')">
                  <Check :size="15" /> Approve
                </button>
                <button class="btn-secondary flex-1" :disabled="busy === item.id" @click="decide(item.id, 'reject')">
                  <X :size="15" /> Reject
                </button>
              </div>
              <p class="text-[10px] leading-4 text-ink-400">Approval promotes the claim into canonical tables and queues a search reindex.</p>
            </aside>
          </div>
        </article>
      </div>
    </template>
  </div>
</template>
