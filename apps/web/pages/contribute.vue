<script setup lang="ts">
import { CheckCircle2, Info, LockKeyhole, Send, ShieldCheck } from 'lucide-vue-next'
import { humanize } from '~/composables/format'

useHead({ title: 'Contribute' })

const route = useRoute()
const api = useApi()
const { user, can, refresh } = useAuth()

const { data: me } = await useApiFetch<{ user: any }>('/v1/auth/me')
if (me.value?.user) user.value = me.value.user

// The API caps `limit` at 100, so a single request only ever returned the first
// 100 alphabetically. Walk the cursor so every technique is selectable.
const techniques = ref<Array<{ slug: string; name: string }>>([])
{
  let cursor: string | null = null
  for (let guard = 0; guard < 50; guard += 1) {
    const path = cursor
      ? `/v1/techniques?limit=100&cursor=${encodeURIComponent(cursor)}`
      : '/v1/techniques?limit=100'
    const pageData = await api(path) as { techniques: Array<{ slug: string; name: string }>; next_cursor: string | null }
    techniques.value.push(...(pageData.techniques || []))
    cursor = pageData.next_cursor || null
    if (!cursor) break
  }
}

const { data: positionData } = await useApiFetch<{ positions: Array<{ slug: string; name: string }> }>('/v1/positions?limit=100', { default: () => ({ positions: [] }) })

const kind = ref('NEW_TRANSITION')
const form = reactive({
  technique_slug: typeof route.query.tech === 'string' ? route.query.tech : '',
  from_position_slug: 'closed-guard',
  to_position_slug: 'side-control',
  type: 'SWEEP',
  external_id: '',
  title: '',
  channel: '',
  start_seconds: 0,
  text: '',
  language: 'en',
  style: 'BJJ',
  field: 'summary',
  value: '',
  slug: '',
  name: '',
  summary: '',
  difficulty: 'BEGINNER',
  risk_level: 'MEDIUM',
})
const note = ref('')
const busy = ref(false)
const message = ref('')
const failed = ref('')
const mine = ref<any[]>([])

const kinds = [
  { value: 'NEW_TRANSITION', label: 'New transition' },
  { value: 'NEW_VIDEO', label: 'New video reference' },
  { value: 'NEW_ALIAS', label: 'New alias' },
  { value: 'CORRECTION', label: 'Correction' },
  { value: 'NEW_TECHNIQUE', label: 'New technique' },
]
const transitionTypes = ['SWEEP', 'PASS', 'SUBMISSION', 'ESCAPE', 'TAKEDOWN', 'THROW', 'PIN', 'RECOVERY', 'TRANSITION']
const correctionFields = ['summary', 'description_md', 'difficulty', 'risk_level', 'canonical_name']

function payload(): Record<string, unknown> {
  switch (kind.value) {
    case 'NEW_TRANSITION':
      return {
        technique_slug: form.technique_slug,
        from_position_slug: form.from_position_slug,
        to_position_slug: form.to_position_slug,
        type: form.type,
      }
    case 'NEW_VIDEO':
      return {
        technique_slug: form.technique_slug,
        external_id: form.external_id,
        title: form.title,
        channel: form.channel,
        start_seconds: Number(form.start_seconds) || 0,
      }
    case 'NEW_ALIAS':
      return { technique_slug: form.technique_slug, text: form.text, language: form.language, style: form.style }
    case 'CORRECTION':
      return { technique_slug: form.technique_slug, field: form.field, value: form.value }
    default:
      return {
        slug: form.slug, name: form.name, summary: form.summary,
        difficulty: form.difficulty, risk_level: form.risk_level,
      }
  }
}

async function loadMine() {
  if (!can('CONTRIBUTOR', 'EDITOR', 'MODERATOR', 'ADMIN')) return
  try {
    const response = await api<{ contributions: any[] }>('/v1/contributions/mine')
    mine.value = response.contributions
  } catch {
    mine.value = []
  }
}

async function submit() {
  busy.value = true
  message.value = ''
  failed.value = ''
  try {
    const key = typeof crypto !== 'undefined' && crypto.randomUUID ? crypto.randomUUID() : `local-${Date.now()}`
    await api('/v1/contributions', {
      method: 'POST',
      body: { kind: kind.value, payload: payload(), note: note.value },
      headers: { 'Idempotency-Key': key },
    })
    message.value = 'Submitted for review. A moderator will check provenance before anything becomes canonical.'
    note.value = ''
    await loadMine()
  } catch (error: any) {
    failed.value = error?.data?.error?.message || 'Submission failed. Please check the fields and try again.'
  } finally {
    busy.value = false
  }
}

onMounted(loadMine)
watch(() => user.value?.id, () => loadMine())
</script>

<template>
  <div class="mx-auto max-w-5xl px-4 py-10 sm:px-6 lg:px-8">
    <p class="text-xs font-bold uppercase tracking-widest text-brand-600">Community input</p>
    <h1 class="section-title mt-2">Contribute a change</h1>
    <p class="mt-2 max-w-2xl text-sm leading-7 text-ink-500">
      Contributions never write directly to the encyclopedia. Each submission enters the review queue with its author and payload intact.
    </p>

    <div v-if="!can('CONTRIBUTOR', 'EDITOR', 'MODERATOR', 'ADMIN')" class="card mt-8 flex flex-col items-center px-6 py-14 text-center">
      <LockKeyhole :size="30" class="text-ink-400" />
      <h2 class="mt-4 font-display text-xl font-bold text-ink-900">Sign in with a contributor role</h2>
      <p class="mt-2 max-w-md text-sm text-ink-500">
        Use the demo sign-in menu in the header and pick <strong>Contributor</strong>, <strong>Editor</strong>, <strong>Moderator</strong> or <strong>Admin</strong>.
        Readers can browse, search and explore the full graph.
      </p>
      <div class="mt-5 flex flex-wrap justify-center gap-2 text-xs text-ink-500">
        <span class="chip">No credentials stored</span>
        <span class="chip">Role-gated writes</span>
        <span class="chip">Idempotent submissions</span>
      </div>
    </div>

    <div v-else class="mt-8 grid gap-6 lg:grid-cols-[1fr_300px]">
      <div class="card p-6">
        <div class="flex items-center gap-2 text-sm font-bold text-ink-900">
          <Send :size="16" class="text-brand-600" /> New submission
          <span class="badge ml-auto bg-brand-50 text-brand-700">{{ user?.role }}</span>
        </div>

        <form class="mt-5 space-y-4" @submit.prevent="submit">
          <div>
            <label class="label">Contribution type</label>
            <select v-model="kind" class="input">
              <option v-for="option in kinds" :key="option.value" :value="option.value">{{ option.label }}</option>
            </select>
          </div>

          <template v-if="kind !== 'NEW_TECHNIQUE'">
            <div>
              <label class="label">Technique</label>
              <select v-model="form.technique_slug" class="input" required>
                <option value="" disabled>Select a technique…</option>
                <option v-for="tech in techniques" :key="tech.slug" :value="tech.slug">{{ tech.name }}</option>
              </select>
            </div>
          </template>

          <template v-if="kind === 'NEW_TRANSITION'">
            <div class="grid gap-4 sm:grid-cols-2">
              <div>
                <label class="label">From position</label>
                <select v-model="form.from_position_slug" class="input">
                  <option v-for="position in positionData?.positions" :key="position.id" :value="position.slug">{{ position.name }}</option>
                </select>
              </div>
              <div>
                <label class="label">To position</label>
                <select v-model="form.to_position_slug" class="input">
                  <option v-for="position in positionData?.positions" :key="position.id" :value="position.slug">{{ position.name }}</option>
                </select>
              </div>
            </div>
            <div>
              <label class="label">Transition type</label>
              <select v-model="form.type" class="input">
                <option v-for="type in transitionTypes" :key="type" :value="type">{{ humanize(type) }}</option>
              </select>
            </div>
          </template>

          <template v-else-if="kind === 'NEW_VIDEO'">
            <div class="grid gap-4 sm:grid-cols-2">
              <div><label class="label">Video ID</label><input v-model="form.external_id" class="input" required placeholder="YouTube video ID" /></div>
              <div><label class="label">Start at (seconds)</label><input v-model.number="form.start_seconds" class="input" type="number" min="0" /></div>
            </div>
            <div class="grid gap-4 sm:grid-cols-2">
              <div><label class="label">Title</label><input v-model="form.title" class="input" required /></div>
              <div><label class="label">Channel</label><input v-model="form.channel" class="input" /></div>
            </div>
          </template>

          <template v-else-if="kind === 'NEW_ALIAS'">
            <div class="grid gap-4 sm:grid-cols-3">
              <div><label class="label">Alias text</label><input v-model="form.text" class="input" required /></div>
              <div>
                <label class="label">Language</label>
                <select v-model="form.language" class="input">
                  <option v-for="lang in ['en', 'pt', 'ja', 'ru', 'es', 'fr']" :key="lang" :value="lang">{{ lang }}</option>
                </select>
              </div>
              <div>
                <label class="label">Style</label>
                <select v-model="form.style" class="input">
                  <option v-for="style in ['ANY', 'BJJ', 'JUDO', 'SAMBO', 'CATCH', 'LUTA_LIVRE']" :key="style" :value="style">{{ style }}</option>
                </select>
              </div>
            </div>
          </template>

          <template v-else-if="kind === 'CORRECTION'">
            <div class="grid gap-4 sm:grid-cols-2">
              <div>
                <label class="label">Field</label>
                <select v-model="form.field" class="input">
                  <option v-for="field in correctionFields" :key="field" :value="field">{{ field }}</option>
                </select>
              </div>
              <div><label class="label">New value</label><input v-model="form.value" class="input" required /></div>
            </div>
          </template>

          <template v-else>
            <div class="grid gap-4 sm:grid-cols-2">
              <div><label class="label">Slug</label><input v-model="form.slug" class="input" required placeholder="kebab-case" /></div>
              <div><label class="label">Name</label><input v-model="form.name" class="input" required /></div>
            </div>
            <div><label class="label">Summary</label><textarea v-model="form.summary" class="input" rows="3" /></div>
            <div class="grid gap-4 sm:grid-cols-2">
              <div>
                <label class="label">Difficulty</label>
                <select v-model="form.difficulty" class="input">
                  <option v-for="value in ['BEGINNER', 'INTERMEDIATE', 'ADVANCED']" :key="value" :value="value">{{ value }}</option>
                </select>
              </div>
              <div>
                <label class="label">Risk</label>
                <select v-model="form.risk_level" class="input">
                  <option v-for="value in ['LOW', 'MEDIUM', 'HIGH']" :key="value" :value="value">{{ value }}</option>
                </select>
              </div>
            </div>
          </template>

          <div>
            <label class="label">Note for the moderator (optional)</label>
            <textarea v-model="note" class="input" rows="2" placeholder="Why is this change useful?" />
          </div>

          <div v-if="message" class="flex items-start gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800">
            <CheckCircle2 :size="16" class="mt-0.5 shrink-0" /> {{ message }}
          </div>
          <div v-if="failed" class="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">{{ failed }}</div>

          <button class="btn-primary" type="submit" :disabled="busy">
            <Send :size="15" /> {{ busy ? 'Submitting…' : 'Submit for review' }}
          </button>
        </form>
      </div>

      <aside class="space-y-4">
        <div class="card p-5">
          <h2 class="flex items-center gap-2 font-display text-base font-bold text-ink-900"><ShieldCheck :size="16" class="text-emerald-600 dark:text-emerald-400" /> Review gate</h2>
          <p class="mt-2 text-xs leading-6 text-ink-500">
            Every submission is stored as untrusted. A moderator checks the payload, source and duplicate status before promotion into the canonical record.
          </p>
        </div>
        <div class="card p-5">
          <h2 class="font-display text-base font-bold text-ink-900">Your submissions</h2>
          <p v-if="!mine.length" class="mt-2 text-xs text-ink-500">Nothing submitted yet in this session.</p>
          <div v-for="item in mine.slice(0, 8)" :key="item.id" class="mt-3 border-t border-ink-100 pt-3 first:border-0 first:pt-0">
            <p class="text-xs font-bold text-ink-800">{{ humanize(item.kind) }}</p>
            <p class="mt-0.5 text-[11px] text-ink-400">{{ item.id }} · {{ item.status }}</p>
          </div>
        </div>
        <p class="flex gap-2 px-1 text-[11px] leading-5 text-ink-400">
          <Info :size="13" class="mt-0.5 shrink-0" /> Rate limit: 10 submissions per hour. Duplicate transition slugs are rejected.
        </p>
      </aside>
    </div>
  </div>
</template>
