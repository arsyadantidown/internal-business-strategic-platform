<script setup lang="ts">
import { useRouter } from 'vue-router'
import type { EngineeringFeaturedPortfolioItem } from '../../types/engineering.types'

interface Props {
  items: EngineeringFeaturedPortfolioItem[]
}

defineProps<Props>()

const router = useRouter()

const STOCK_COVER_FALLBACK =
  'https://images.unsplash.com/photo-1551434678-e076c223a692?q=80&w=400&auto=format&fit=crop'

const goToPortfolioDetail = (id: string) => {
  router.push(`/portofolio/${id}`)
}
</script>

<template>
  <div
    class="flex h-full flex-col justify-between rounded-2xl border border-slate-200/80 bg-white p-5 shadow-2xs space-y-3"
  >
    <div>
      <h3 class="text-sm font-bold text-slate-900">Featured Portfolio</h3>
      <p class="text-[11px] text-slate-500">
        Highlighted active and completed project records ({{ items.length }} items)
      </p>
    </div>

    <div v-if="items.length" class="space-y-2">
      <button
        v-for="item in items"
        :key="item.id"
        type="button"
        class="group flex w-full items-center gap-3 rounded-xl border border-slate-100 bg-slate-50/40 p-2 text-left transition-all hover:border-blue-200 hover:bg-blue-50/40 cursor-pointer"
        @click="goToPortfolioDetail(item.id)"
      >
        <div class="h-10 w-14 shrink-0 overflow-hidden rounded-lg bg-slate-200">
          <img
            :src="item.cover_image_url || STOCK_COVER_FALLBACK"
            :alt="item.project_name"
            class="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
            loading="lazy"
          />
        </div>
        <div class="min-w-0 flex-1">
          <p
            class="truncate text-xs font-bold text-slate-800 group-hover:text-blue-600 transition-colors"
          >
            {{ item.project_code }}: {{ item.project_name }}
          </p>
          <p class="text-[10px] text-slate-400">Klik untuk lihat detail project</p>
        </div>
        <UIcon
          name="i-lucide-chevron-right"
          class="h-4 w-4 shrink-0 text-slate-300 transition-colors group-hover:text-blue-500"
        />
      </button>
    </div>

    <div v-else class="flex flex-1 flex-col items-center justify-center py-8 text-center">
      <UIcon name="i-lucide-folder-open" class="h-7 w-7 text-slate-300" />
      <p class="mt-1.5 text-xs font-medium text-slate-500">No featured projects available</p>
    </div>

    <p v-if="items.length" class="text-[11px] text-slate-400">
      Showing all {{ items.length }} featured items
    </p>
  </div>
</template>
