<script setup lang="ts">
const route = useRoute()

// Daftar prefix rute internal yang punya Sidebar & Navbar
const internalPrefixes = [
  '/dashboard',
  '/admin',
  '/partnership',
  '/portofolio',
  '/analytics',
  '/notifications'
]

// Sidebar HANYA tampil untuk rute internal yang sah
const showSidebar = computed(() => {
  return internalPrefixes.some(prefix => route.path.startsWith(prefix))
})

const breadcrumb = computed(() =>
  route.path.startsWith('/notifications')
    ? [{ label: 'Notifications' }, { label: 'All Notifications', current: true }]
    : []
)
</script>

<template>
  <div
    v-if="showSidebar"
    class="flex h-screen w-full overflow-hidden bg-slate-50 text-slate-900 relative"
  >
    <LayoutAppSidebar />
    <div class="flex flex-1 flex-col overflow-hidden">
      <LayoutAppNavbar :breadcrumb="breadcrumb" />
      <main class="flex-1 overflow-y-auto px-8 py-6">
        <slot />
      </main>
    </div>
  </div>

  <div
    v-else
    class="min-h-screen w-full bg-white"
  >
    <slot />
  </div>
</template>
