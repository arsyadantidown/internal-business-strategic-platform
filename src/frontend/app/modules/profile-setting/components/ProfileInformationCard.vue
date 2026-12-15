<script setup lang="ts">
import { computed, reactive, onUnmounted, ref, watch } from 'vue'
import { useProfileSettingStore } from '../stores/profile-setting.store'

interface Props {
  initialFullName: string
  initialEmail: string
}

const props = defineProps<Props>()

const toast = useToast()
const profileSettingStore = useProfileSettingStore()

const fullName = ref(props.initialFullName)
const email = ref(props.initialEmail)
const photoPreview = ref<string | null>(null)
const fileInputRef = ref<HTMLInputElement | null>(null)

const isOtpModalOpen = ref(false)
const pendingNewEmail = ref('')
const otpCode = ref('')
const resendCooldown = ref(0)
let cooldownTimer: ReturnType<typeof setInterval> | null = null

const startCooldown = (seconds = 60) => {
  resendCooldown.value = seconds
  if (cooldownTimer) clearInterval(cooldownTimer)
  cooldownTimer = setInterval(() => {
    if (resendCooldown.value > 0) {
      resendCooldown.value -= 1
    } else if (cooldownTimer) {
      clearInterval(cooldownTimer)
      cooldownTimer = null
    }
  }, 1000)
}

onUnmounted(() => {
  if (cooldownTimer) clearInterval(cooldownTimer)
})

const isSaving = computed(
  () => profileSettingStore.isUpdatingProfile || profileSettingStore.isRequestingEmailChange
)

const closeOtpModal = (cancelled = true) => {
  isOtpModalOpen.value = false
  otpCode.value = ''
  if (cancelled) {
    email.value = props.initialEmail
    changedFields.email = false
    toast.add({
      title: 'Perubahan email dibatalkan',
      description: 'Email akun tetap menggunakan email lama.',
      color: 'info'
    })
  }
}

const handleVerifyOtp = async () => {
  const trimmedOtp = otpCode.value.trim()
  if (!trimmedOtp) {
    toast.add({
      title: 'Validasi gagal',
      description: 'Masukkan kode OTP terlebih dahulu.',
      color: 'warning'
    })
    return
  }

  try {
    const res = await profileSettingStore.verifyEmailChange({ otp: trimmedOtp })
    changedFields.email = false
    closeOtpModal(false)
    toast.add({
      title: 'Email diperbarui',
      description: res?.message || 'Email berhasil diperbarui.',
      color: 'success'
    })
  } catch (err: any) {
    const detail = err?.response?.data?.detail || err?.message || 'OTP tidak valid.'
    toast.add({
      title: 'Verifikasi gagal',
      description: typeof detail === 'string' ? detail : 'Gagal memverifikasi OTP.',
      color: 'error'
    })
  }
}

const handleResendOtp = async () => {
  if (resendCooldown.value > 0 || !pendingNewEmail.value) return
  try {
    await profileSettingStore.requestEmailChange({ new_email: pendingNewEmail.value })
    startCooldown(60)
    toast.add({
      title: 'OTP dikirim ulang',
      description: `Kode OTP baru telah dikirim ke ${pendingNewEmail.value}.`,
      color: 'success'
    })
  } catch (err: any) {
    const detail = err?.response?.data?.detail || err?.message || 'Gagal mengirim ulang OTP.'
    toast.add({
      title: 'Gagal kirim OTP',
      description:
        typeof detail === 'string' ? detail : 'Tunggu beberapa saat sebelum mencoba lagi.',
      color: 'error'
    })
  }
}

const changedFields = reactive({
  fullName: false,
  email: false,
  photo: false
})

watch(
  () => [props.initialFullName, props.initialEmail] as const,
  ([newName, newEmail]) => {
    fullName.value = newName
    email.value = newEmail
    changedFields.fullName = false
    changedFields.email = false
  }
)

watch(fullName, (val) => {
  changedFields.fullName = val.trim() !== props.initialFullName
})

watch(email, (val) => {
  changedFields.email = val.trim() !== props.initialEmail
})

watch(photoPreview, (val) => {
  changedFields.photo = val !== null
})

const isDirty = computed(() => changedFields.fullName || changedFields.email || changedFields.photo)

// ... (triggerFileSelect, handleFileChange, removePhoto tetap sama)

const handleSaveProfile = async () => {
  if (!isDirty.value) return

  if (changedFields.fullName) {
    const trimmedName = fullName.value.trim()
    if (!trimmedName) {
      toast.add({
        title: 'Validasi gagal',
        description: 'Full Name tidak boleh kosong.',
        color: 'warning'
      })
      return
    }

    try {
      const res = await profileSettingStore.updateProfile({
        full_name: trimmedName
      })
      changedFields.fullName = false
      toast.add({
        title: 'Profile updated',
        description: res?.message || 'Nama berhasil diperbarui.',
        color: 'success'
      })
    } catch (err: any) {
      const detail = err?.response?.data?.detail || err?.message || 'Gagal memperbarui nama.'
      toast.add({
        title: 'Update profile gagal',
        description:
          typeof detail === 'string' ? detail : 'Terjadi kesalahan saat memperbarui nama.',
        color: 'error'
      })
      return
    }
  }

  if (changedFields.email) {
    const trimmedEmail = email.value.trim()
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    if (!trimmedEmail || !emailRegex.test(trimmedEmail)) {
      toast.add({
        title: 'Validasi gagal',
        description: 'Format email baru tidak valid.',
        color: 'warning'
      })
      return
    }

    try {
      await profileSettingStore.requestEmailChange({ new_email: trimmedEmail })
      pendingNewEmail.value = trimmedEmail
      otpCode.value = ''
      isOtpModalOpen.value = true
      startCooldown(60)
    } catch (err: any) {
      const detail =
        err?.response?.data?.detail || err?.message || 'Gagal mengirim OTP ke email baru.'
      toast.add({
        title: 'Gagal ganti email',
        description: typeof detail === 'string' ? detail : 'Terjadi kesalahan saat meminta OTP.',
        color: 'error'
      })
      return
    }
  }

  if (changedFields.photo) {
    toast.add({
      title: 'Belum tersedia',
      description: 'Fitur ganti foto belum tersedia saat ini.',
      color: 'info'
    })
  }
}
</script>

<template>
  <section
    class="flex flex-col justify-between rounded-xl border border-slate-200/80 bg-white p-6 shadow-xs"
  >
    <div>
      <h2 class="text-sm font-bold text-slate-900">Profile Information</h2>
      <p class="mt-0.5 text-xs text-slate-500">
        Update your profile photo, display name, and email address.
      </p>

      <div class="mt-5 space-y-5">
        <!-- Profile Photo -->
        <div>
          <label class="mb-2 block text-xs font-semibold text-slate-800"> Profile Photo </label>
          <div
            class="flex items-center gap-4 rounded-xl border border-slate-200/80 bg-slate-50/50 p-4"
          >
            <div
              class="flex h-14 w-14 shrink-0 items-center justify-center overflow-hidden rounded-full bg-blue-100/80 text-blue-600"
            >
              <img
                v-if="photoPreview"
                :src="photoPreview"
                alt="Profile photo preview"
                class="h-full w-full object-cover"
              />
              <UIcon v-else name="i-lucide-user" class="h-6 w-6 text-blue-400" />
            </div>

            <div class="space-y-1.5">
              <div class="flex items-center gap-3">
                <input
                  ref="fileInputRef"
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  class="hidden"
                  @change="handleFileChange"
                />
                <button
                  type="button"
                  class="inline-flex h-8.5 items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 text-xs font-semibold text-slate-700 shadow-2xs transition-colors hover:bg-slate-50 cursor-pointer"
                  @click="triggerFileSelect"
                >
                  <UIcon name="i-lucide-camera" class="h-3.5 w-3.5 text-slate-500" />
                  <span>Change Photo</span>
                </button>

                <button
                  type="button"
                  class="text-xs font-semibold text-rose-600 transition-colors hover:text-rose-700 cursor-pointer"
                  @click="removePhoto"
                >
                  Remove
                </button>
              </div>
              <p class="text-[11px] text-slate-400">JPG, PNG, or WebP. Max size 2MB.</p>
            </div>
          </div>
        </div>

        <!-- Full Name -->
        <div>
          <label for="profile-full-name" class="mb-1.5 block text-xs font-semibold text-slate-800">
            Full Name <span class="text-rose-500">*</span>
          </label>
          <input
            id="profile-full-name"
            v-model="fullName"
            type="text"
            placeholder="Enter your full name"
            class="h-10 w-full rounded-lg border border-slate-200 bg-white px-3.5 text-xs text-slate-800 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          />
          <p class="mt-1.5 text-[11px] text-slate-400">
            Visible across audit logs and admin activity records.
          </p>
        </div>

        <!-- Email Address -->
        <div>
          <label for="profile-email" class="mb-1.5 block text-xs font-semibold text-slate-800">
            Email Address <span class="text-rose-500">*</span>
          </label>
          <div class="relative">
            <UIcon
              name="i-lucide-mail"
              class="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-slate-400"
            />
            <input
              id="profile-email"
              v-model="email"
              type="email"
              placeholder="name@company.com"
              class="h-10 w-full rounded-lg border border-slate-200 bg-white pr-3.5 pl-10 text-xs text-slate-800 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            />
          </div>
          <p class="mt-1.5 text-[11px] text-slate-400">
            Used for sign-in and account notifications.
          </p>
        </div>
      </div>
    </div>

    <div class="mt-6 flex justify-end border-t border-slate-100 pt-4">
      <button
        type="button"
        :disabled="!isDirty || profileSettingStore.isUpdatingProfile"
        class="inline-flex h-9 items-center gap-1.5 rounded-lg px-4 text-xs font-semibold transition-colors cursor-pointer disabled:cursor-not-allowed"
        :class="
          isDirty
            ? 'bg-blue-600 text-white hover:bg-blue-700 shadow-xs'
            : 'bg-slate-200/80 text-slate-600'
        "
        @click="handleSaveProfile"
      >
        <UIcon
          :name="profileSettingStore.isUpdatingProfile ? 'i-lucide-loader-2' : 'i-lucide-save'"
          class="h-3.5 w-3.5"
          :class="{ 'animate-spin': profileSettingStore.isUpdatingProfile }"
        />
        <span>{{ isSaving ? 'Saving...' : 'Save Profile' }}</span>
      </button>
    </div>
  </section>
  <!-- Modal Verifikasi OTP Ganti Email (Tidak bisa close saat klik outside) -->
  <div
    v-if="isOtpModalOpen"
    class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4 backdrop-blur-xs"
  >
    <div class="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-xl">
      <div class="flex items-start justify-between gap-3">
        <div>
          <h3 class="text-sm font-bold text-slate-900">Verifikasi Email Baru</h3>
          <p class="mt-1 text-xs text-slate-500">
            Masukkan kode OTP yang dikirim ke
            <span class="font-semibold text-slate-700">{{ pendingNewEmail }}</span
            >.
          </p>
        </div>
        <button
          type="button"
          class="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-600 cursor-pointer"
          @click="closeOtpModal(true)"
        >
          <UIcon name="i-lucide-x" class="h-4 w-4" />
        </button>
      </div>

      <div class="mt-4">
        <label for="email-otp" class="mb-1.5 block text-xs font-semibold text-slate-800">
          Kode OTP <span class="text-rose-500">*</span>
        </label>
        <input
          id="email-otp"
          v-model="otpCode"
          type="text"
          inputmode="numeric"
          maxlength="6"
          placeholder="Masukkan 6 digit OTP"
          class="h-10 w-full rounded-lg border border-slate-200 bg-white px-3.5 text-center text-sm font-semibold tracking-widest text-slate-800 placeholder:font-normal placeholder:tracking-normal placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          @keyup.enter="handleVerifyOtp"
        />
      </div>

      <div class="mt-3 flex items-center justify-between text-xs">
        <span class="text-slate-500">Tidak menerima kode?</span>
        <button
          type="button"
          :disabled="resendCooldown > 0 || profileSettingStore.isRequestingEmailChange"
          class="font-semibold text-blue-600 hover:text-blue-700 disabled:text-slate-400 cursor-pointer disabled:cursor-not-allowed"
          @click="handleResendOtp"
        >
          {{ resendCooldown > 0 ? `Kirim ulang (${resendCooldown}s)` : 'Kirim ulang OTP' }}
        </button>
      </div>

      <div class="mt-6 flex justify-end gap-2 border-t border-slate-100 pt-4">
        <button
          type="button"
          class="inline-flex h-9 items-center rounded-lg border border-slate-200 bg-white px-4 text-xs font-semibold text-slate-700 hover:bg-slate-50 cursor-pointer"
          @click="closeOtpModal(true)"
        >
          Cancel
        </button>
        <button
          type="button"
          :disabled="!otpCode.trim() || profileSettingStore.isVerifyingEmailChange"
          class="inline-flex h-9 items-center gap-1.5 rounded-lg bg-blue-600 px-4 text-xs font-semibold text-white hover:bg-blue-700 disabled:bg-slate-200 disabled:text-slate-500 cursor-pointer disabled:cursor-not-allowed"
          @click="handleVerifyOtp"
        >
          <UIcon
            v-if="profileSettingStore.isVerifyingEmailChange"
            name="i-lucide-loader-2"
            class="h-3.5 w-3.5 animate-spin"
          />
          <span>{{
            profileSettingStore.isVerifyingEmailChange ? 'Verifying...' : 'Verify OTP'
          }}</span>
        </button>
      </div>
    </div>
  </div>
</template>
