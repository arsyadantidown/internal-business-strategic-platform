<script setup lang="ts">
import { computed } from 'vue'

interface StatMetric {
  title: string
  value: string | number
  iconSrc: string
  badgeText?: string
  overdueText?: string
  subText?: string
  progress?: number
}

const props = withDefaults(
  defineProps<{
    stats?: StatMetric[]
  }>(),
  {
    stats: () => []
  }
)

const topStats = computed(() => props.stats.slice(0, 4))
const bottomStats = computed(() => props.stats.slice(4))
</script>

<template>
  <div class="space-y-3.5 font-sans">
    <!-- 4 Card Utama -->
    <div class="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-4">
      <div
        v-for="(item, idx) in topStats"
        :key="idx"
        class="flex flex-col justify-between rounded-2xl border border-slate-200/80 bg-white p-4 shadow-2xs hover:shadow-xs transition-shadow"
      >
        <div class="flex items-start gap-3.5">
          <img :src="item.iconSrc" class="h-11 w-11 shrink-0 object-contain" :alt="item.title" />
          <div class="min-w-0 flex-1">
            <p class="text-[11px] font-medium text-slate-500 truncate">
              {{ item.title }}
            </p>
            <p
              class="mt-0.5 text-lg font-bold tracking-tight text-slate-900 font-mono sm:text-xl truncate"
            >
              {{ item.value }}
            </p>
          </div>
        </div>

        <div class="mt-3 flex flex-wrap items-center gap-2 pt-1 border-t border-slate-50">
          <span
            v-if="item.badgeText"
            class="inline-flex items-center rounded-md bg-emerald-50 px-2 py-0.5 text-[11px] font-bold text-emerald-600"
          >
            {{ item.badgeText }}
          </span>
          <span
            v-if="item.overdueText"
            class="inline-flex items-center rounded-md bg-rose-50 px-2 py-0.5 text-[11px] font-bold text-rose-600"
          >
            {{ item.overdueText }}
          </span>
          <span v-if="item.subText" class="text-[11px] font-normal text-slate-400 truncate">
            {{ item.subText }}
          </span>
        </div>
      </div>
    </div>

    <!-- 2 Card Tambahan (Posisi di Tengah) -->
    <div v-if="bottomStats.length > 0" class="flex flex-wrap justify-center gap-3.5">
      <div
        v-for="(item, idx) in bottomStats"
        :key="idx"
        class="w-full sm:w-[calc(50%-0.4375rem)] lg:w-[calc(25%-0.65625rem)] flex flex-col justify-between rounded-2xl border border-slate-200/80 bg-white p-4 shadow-2xs hover:shadow-xs transition-shadow"
      >
        <div class="flex items-start gap-3.5">
          <img :src="item.iconSrc" class="h-11 w-11 shrink-0 object-contain" :alt="item.title" />
          <div class="min-w-0 flex-1">
            <p class="text-[11px] font-medium text-slate-500 truncate">
              {{ item.title }}
            </p>
            <p
              class="mt-0.5 text-lg font-bold tracking-tight text-slate-900 font-mono sm:text-xl truncate"
            >
              {{ item.value }}
            </p>
          </div>
        </div>

        <!-- Progress Bar khusus Completion Rate -->
        <div v-if="item.progress !== undefined" class="mt-4">
          <div class="h-2 w-full overflow-hidden rounded-full bg-slate-100">
            <div
              class="h-full rounded-full bg-gradient-to-r from-blue-600 to-blue-400 transition-all duration-300"
              :style="{ width: `${item.progress}%` }"
            />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
