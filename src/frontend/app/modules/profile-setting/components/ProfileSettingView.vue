<script setup lang="ts">
import { onMounted } from 'vue'
import { useAuthStore } from '~/modules/auth/stores/auth.store'
import ProfileInformationCard from './ProfileInformationCard.vue'
import ProfilePasswordCard from './ProfilePasswordCard.vue'
import ProfileSettingHeader from './ProfileSettingHeader.vue'

const authStore = useAuthStore()

onMounted(async () => {
  if (!authStore.user) {
    await authStore.fetchCurrentUser()
  }
})
</script>

<template>
  <div class="space-y-5">
    <ProfileSettingHeader />

    <div class="grid grid-cols-1 gap-5 lg:grid-cols-2">
      <ProfileInformationCard
        :initial-full-name="authStore.user?.full_name ?? ''"
        :initial-email="authStore.user?.email ?? ''"
        :initial-photo-url="authStore.user?.photo_url ?? null"
      />

      <ProfilePasswordCard />
    </div>
  </div>
</template>
