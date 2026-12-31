<script setup lang="ts">
import type { PartnershipStat, StatTone } from './partnership.types'

defineProps<{
  stats: PartnershipStat[]
}>()

const toneClasses: Record<StatTone, string> = {
  blue: 'bg-blue-50 text-blue-600',
  emerald: 'bg-emerald-50 text-emerald-600',
  amber: 'bg-amber-50 text-amber-600',
  orange: 'bg-orange-50 text-orange-600',
  rose: 'bg-rose-50 text-rose-600'
}
</script>

<template>
  <div class="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
    <article
      v-for="stat in stats"
      :key="stat.key"
      class="flex h-[82px] min-w-0 items-center gap-3 rounded-xl border border-slate-200/80 bg-white px-4 shadow-2xs"
    >
      <div
        class="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg"
        :class="toneClasses[stat.tone]"
      >
        <UIcon
          :name="stat.icon"
          class="h-5 w-5"
        />
      </div>

      <div class="min-w-0 flex-1">
        <p class="truncate text-xs leading-4 font-semibold text-slate-500">
          {{ stat.label }}
        </p>
        <p class="text-[22px] leading-7 font-bold text-slate-900">
          {{ stat.value }}
        </p>
        <p
          v-if="stat.hint"
          class="truncate text-[11px] leading-3.5 text-slate-400"
        >
          {{ stat.hint }}
        </p>
      </div>
    </article>
  </div>
</template>
