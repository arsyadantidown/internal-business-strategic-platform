<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  locationName?: string | null
}

const props = defineProps<Props>()

const isEmpty = computed(() => {
  const val = (props.locationName || '').trim()
  return !val || val === '-'
})

const mapEmbedUrl = computed(() => {
  if (isEmpty.value) return ''
  const query = encodeURIComponent(props.locationName!.trim())
  return `https://maps.google.com/maps?q=${query}&t=&z=12&ie=UTF8&iwloc=&output=embed`
})
</script>

<template>
  <div class="space-y-3 rounded-2xl border border-slate-200/80 bg-white p-5 shadow-2xs">
    <!-- Header -->
    <div class="flex items-center gap-2 border-b border-slate-100 pb-3 text-slate-900">
      <UIcon name="i-lucide-map-pin" class="h-4 w-4 text-blue-600" />
      <h3 class="text-sm font-bold">Project Location</h3>
    </div>

    <!-- Empty State -->
    <div
      v-if="isEmpty"
      class="flex h-36 flex-col items-center justify-center gap-1.5 rounded-xl border border-dashed border-rose-200 bg-rose-50/60 p-4 text-center"
    >
      <UIcon name="i-lucide-map-pin-off" class="h-6 w-6 text-rose-400" />
      <p class="text-xs font-semibold text-rose-700">Lokasi project belum diisi</p>
      <p class="text-[11px] text-rose-600">Harap segera dilengkapi.</p>
    </div>

    <!-- Embedded Map -->
    <div v-else class="space-y-2">
      <div
        class="relative h-44 w-full overflow-hidden rounded-xl border border-slate-200 bg-slate-100"
      >
        <iframe
          :src="mapEmbedUrl"
          class="h-full w-full border-0"
          loading="lazy"
          referrerpolicy="no-referrer-when-downgrade"
          allowfullscreen
          :title="`Peta lokasi ${locationName}`"
        />
      </div>

      <div class="flex items-center gap-1.5 text-xs font-medium text-slate-600">
        <UIcon name="i-lucide-map-pin" class="h-3.5 w-3.5 shrink-0 text-rose-500" />
        <span class="truncate">{{ locationName }}</span>
      </div>
    </div>
  </div>
</template>
