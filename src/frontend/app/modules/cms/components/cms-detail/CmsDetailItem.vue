<script setup lang="ts">
interface Props {
  label: string
  value?: string
  items?: string[]
  full?: boolean
}

withDefaults(defineProps<Props>(), {
  value: '',
  full: false
})
</script>

<template>
  <div
    class="min-w-0"
    :class="[
      full ? 'sm:col-span-full' : '',
      items !== undefined ? 'rounded-xl border border-slate-200/80 bg-slate-50/50 p-3' : ''
    ]"
  >
    <p class="text-[9px] font-bold uppercase tracking-wide text-slate-400">
      {{ label }}
    </p>

    <ul
      v-if="items?.length"
      class="mt-2 space-y-1.5"
    >
      <li
        v-for="(item, idx) in items"
        :key="idx"
        class="flex items-start gap-2 text-xs font-medium leading-relaxed text-slate-700"
      >
        <span class="mt-1.5 size-1.5 shrink-0 rounded-full bg-slate-400" />
        <span>{{ item }}</span>
      </li>
    </ul>

    <p
      v-else
      class="mt-0.5 break-words text-xs font-semibold leading-relaxed text-slate-700"
    >
      {{ value || '—' }}
    </p>
  </div>
</template>
