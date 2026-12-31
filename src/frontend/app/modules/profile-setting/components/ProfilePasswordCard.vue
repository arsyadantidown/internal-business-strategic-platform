<script setup lang="ts">
import { computed, ref } from 'vue'
import { useProfileSettingStore } from '../stores/profile-setting.store'

const toast = useToast()
const profileSettingStore = useProfileSettingStore()

const currentPassword = ref('')
const newPassword = ref('')
const confirmPassword = ref('')

const showCurrent = ref(false)
const showNew = ref(false)
const showConfirm = ref(false)

const hasMinLength = computed(() => newPassword.value.length >= 8)
const hasLetter = computed(() => /[a-zA-Z]/.test(newPassword.value))
const hasNumber = computed(() => /\d/.test(newPassword.value))
const isConfirmed = computed(
  () => newPassword.value.length > 0 && newPassword.value === confirmPassword.value
)
const isDifferentFromCurrent = computed(
  () => newPassword.value.length > 0 && newPassword.value !== currentPassword.value
)

const isValid = computed(
  () =>
    currentPassword.value.trim().length > 0 &&
    hasMinLength.value &&
    hasLetter.value &&
    hasNumber.value &&
    isConfirmed.value &&
    isDifferentFromCurrent.value
)

const rules = computed(() => [
  { label: 'Minimal 8 karakter', met: hasMinLength.value },
  { label: 'Mengandung huruf', met: hasLetter.value },
  { label: 'Mengandung angka', met: hasNumber.value },
  { label: 'Konfirmasi sesuai', met: isConfirmed.value }
])

const resetForm = () => {
  currentPassword.value = ''
  newPassword.value = ''
  confirmPassword.value = ''
  showCurrent.value = false
  showNew.value = false
  showConfirm.value = false
}

const handleUpdatePassword = async () => {
  if (!currentPassword.value.trim()) {
    toast.add({
      title: 'Validasi gagal',
      description: 'Current password wajib diisi.',
      color: 'warning'
    })
    return
  }

  if (!isDifferentFromCurrent.value) {
    toast.add({
      title: 'Validasi gagal',
      description: 'New password tidak boleh sama dengan current password.',
      color: 'warning'
    })
    return
  }

  if (!isValid.value) {
    toast.add({
      title: 'Validasi gagal',
      description: 'Pastikan semua syarat password baru dan konfirmasi sudah terpenuhi.',
      color: 'warning'
    })
    return
  }

  try {
    const res = await profileSettingStore.changePassword({
      old_password: currentPassword.value,
      new_password: newPassword.value
    })
    toast.add({
      title: 'Password updated',
      description: res?.message || 'Password berhasil diperbarui.',
      color: 'success'
    })
    resetForm()
    setTimeout(() => {
      window.location.reload()
    }, 1000)
  } catch (err: any) {
    const detail = err?.response?.data?.detail || err?.message || 'Gagal memperbarui password.'
    toast.add({
      title: 'Update password gagal',
      description:
        typeof detail === 'string' ? detail : 'Terjadi kesalahan saat memperbarui password.',
      color: 'error'
    })
  }
}
</script>

<template>
  <section
    class="flex flex-col justify-between rounded-xl border border-slate-200/80 bg-white p-6 shadow-xs"
  >
    <div>
      <h2 class="text-sm font-bold text-slate-900">Password</h2>
      <p class="mt-0.5 text-xs text-slate-500">
        Update your password to keep your admin account secure.
      </p>

      <div class="mt-5 space-y-4">
        <!-- Current Password -->
        <div>
          <label for="current-password" class="mb-1.5 block text-xs font-semibold text-slate-800">
            Current Password <span class="text-rose-500">*</span>
          </label>
          <div class="relative">
            <UIcon
              name="i-lucide-lock"
              class="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-slate-400"
            />
            <input
              id="current-password"
              v-model="currentPassword"
              :type="showCurrent ? 'text' : 'password'"
              placeholder="Enter current password"
              class="h-10 w-full rounded-lg border border-slate-200 bg-white pr-10 pl-10 text-xs text-slate-800 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            />
            <button
              type="button"
              class="absolute top-1/2 right-3 -translate-y-1/2 text-slate-400 hover:text-slate-600 cursor-pointer"
              @click="showCurrent = !showCurrent"
            >
              <UIcon :name="showCurrent ? 'i-lucide-eye-off' : 'i-lucide-eye'" class="h-4 w-4" />
            </button>
          </div>
        </div>

        <!-- New Password -->
        <div>
          <label for="new-password" class="mb-1.5 block text-xs font-semibold text-slate-800">
            New Password <span class="text-rose-500">*</span>
          </label>
          <div class="relative">
            <UIcon
              name="i-lucide-key-round"
              class="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-slate-400"
            />
            <input
              id="new-password"
              v-model="newPassword"
              :type="showNew ? 'text' : 'password'"
              placeholder="Enter new password"
              class="h-10 w-full rounded-lg border border-slate-200 bg-white pr-10 pl-10 text-xs text-slate-800 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            />
            <button
              type="button"
              class="absolute top-1/2 right-3 -translate-y-1/2 text-slate-400 hover:text-slate-600 cursor-pointer"
              @click="showNew = !showNew"
            >
              <UIcon :name="showNew ? 'i-lucide-eye-off' : 'i-lucide-eye'" class="h-4 w-4" />
            </button>
          </div>
        </div>

        <!-- Confirm New Password -->
        <div>
          <label for="confirm-password" class="mb-1.5 block text-xs font-semibold text-slate-800">
            Confirm New Password <span class="text-rose-500">*</span>
          </label>
          <div class="relative">
            <UIcon
              name="i-lucide-key-round"
              class="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-slate-400"
            />
            <input
              id="confirm-password"
              v-model="confirmPassword"
              :type="showConfirm ? 'text' : 'password'"
              placeholder="Re-enter new password"
              class="h-10 w-full rounded-lg border border-slate-200 bg-white pr-10 pl-10 text-xs text-slate-800 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            />
            <button
              type="button"
              class="absolute top-1/2 right-3 -translate-y-1/2 text-slate-400 hover:text-slate-600 cursor-pointer"
              @click="showConfirm = !showConfirm"
            >
              <UIcon :name="showConfirm ? 'i-lucide-eye-off' : 'i-lucide-eye'" class="h-4 w-4" />
            </button>
          </div>
        </div>

        <!-- Validation Checklist -->
        <div
          class="grid grid-cols-1 gap-2 rounded-xl border border-slate-200/80 bg-slate-50/60 p-3.5 sm:grid-cols-2"
        >
          <div
            v-for="rule in rules"
            :key="rule.label"
            class="flex items-center gap-2 text-xs"
            :class="rule.met ? 'text-emerald-600 font-medium' : 'text-slate-500'"
          >
            <UIcon
              :name="rule.met ? 'i-lucide-check-circle-2' : 'i-lucide-circle'"
              class="h-3.5 w-3.5 shrink-0"
              :class="rule.met ? 'text-emerald-600' : 'text-slate-400'"
            />
            <span>{{ rule.label }}</span>
          </div>
        </div>
      </div>
    </div>

    <div class="mt-6 flex justify-end border-t border-slate-100 pt-4">
      <button
        type="button"
        :disabled="!isValid || profileSettingStore.isUpdatingPassword"
        class="inline-flex h-9 items-center gap-1.5 rounded-lg px-4 text-xs font-semibold transition-colors cursor-pointer disabled:cursor-not-allowed"
        :class="
          isValid
            ? 'bg-blue-600 text-white hover:bg-blue-700 shadow-xs'
            : 'bg-slate-200/80 text-slate-600'
        "
        @click="handleUpdatePassword"
      >
        <UIcon
          :name="
            profileSettingStore.isUpdatingPassword ? 'i-lucide-loader-2' : 'i-lucide-rotate-ccw'
          "
          class="h-3.5 w-3.5"
          :class="{ 'animate-spin': profileSettingStore.isUpdatingPassword }"
        />
        <span>{{
          profileSettingStore.isUpdatingPassword ? 'Updating...' : 'Update Password'
        }}</span>
      </button>
    </div>
  </section>
</template>
