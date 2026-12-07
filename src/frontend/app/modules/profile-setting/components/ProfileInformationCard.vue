<script setup lang="ts">
import { computed, ref, watch } from 'vue'

interface Props {
  initialFullName: string
  initialEmail: string
}

const props = defineProps<Props>()

const toast = useToast()

const fullName = ref(props.initialFullName)
const email = ref(props.initialEmail)
const photoPreview = ref<string | null>(null)
const fileInputRef = ref<HTMLInputElement | null>(null)

watch(
  () => [props.initialFullName, props.initialEmail] as const,
  ([newName, newEmail]) => {
    fullName.value = newName
    email.value = newEmail
  }
)

const isDirty = computed(() =>
  fullName.value.trim() !== props.initialFullName ||
  email.value.trim() !== props.initialEmail ||
  photoPreview.value !== null
)

const triggerFileSelect = () => {
  fileInputRef.value?.click()
}

const handleFileChange = (event: Event) => {
  const file = (event.target as HTMLInputElement).files?.[0]
  if (!file) return

  if (file.size > 2 * 1024 * 1024) {
    toast.add({
      title: 'File too large',
      description: 'Maximum profile photo size is 2MB.',
      color: 'error'
    })
    return
  }

  photoPreview.value = URL.createObjectURL(file)
}

const removePhoto = () => {
  photoPreview.value = null
  if (fileInputRef.value) {
    fileInputRef.value.value = ''
  }
}

const handleSaveProfile = () => {
  toast.add({
    title: 'Profile update not connected yet',
    description: 'Backend API for updating profile is not available yet.',
    color: 'info'
  })
}
</script>

<template>
  <section class="flex flex-col justify-between rounded-xl border border-slate-200/80 bg-white p-6 shadow-xs">
    <div>
      <h2 class="text-sm font-bold text-slate-900">
        Profile Information
      </h2>
      <p class="mt-0.5 text-xs text-slate-500">
        Update your profile photo, display name, and email address.
      </p>

      <div class="mt-5 space-y-5">
        <!-- Profile Photo -->
        <div>
          <label class="mb-2 block text-xs font-semibold text-slate-800">
            Profile Photo
          </label>
          <div class="flex items-center gap-4 rounded-xl border border-slate-200/80 bg-slate-50/50 p-4">
            <div class="flex h-14 w-14 shrink-0 items-center justify-center overflow-hidden rounded-full bg-blue-100/80 text-blue-600">
              <img
                v-if="photoPreview"
                :src="photoPreview"
                alt="Profile photo preview"
                class="h-full w-full object-cover"
              >
              <UIcon
                v-else
                name="i-lucide-user"
                class="h-6 w-6 text-blue-400"
              />
            </div>

            <div class="space-y-1.5">
              <div class="flex items-center gap-3">
                <input
                  ref="fileInputRef"
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  class="hidden"
                  @change="handleFileChange"
                >
                <button
                  type="button"
                  class="inline-flex h-8.5 items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 text-xs font-semibold text-slate-700 shadow-2xs transition-colors hover:bg-slate-50 cursor-pointer"
                  @click="triggerFileSelect"
                >
                  <UIcon
                    name="i-lucide-camera"
                    class="h-3.5 w-3.5 text-slate-500"
                  />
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
              <p class="text-[11px] text-slate-400">
                JPG, PNG, or WebP. Max size 2MB.
              </p>
            </div>
          </div>
        </div>

        <!-- Full Name -->
        <div>
          <label
            for="profile-full-name"
            class="mb-1.5 block text-xs font-semibold text-slate-800"
          >
            Full Name <span class="text-rose-500">*</span>
          </label>
          <input
            id="profile-full-name"
            v-model="fullName"
            type="text"
            placeholder="Enter your full name"
            class="h-10 w-full rounded-lg border border-slate-200 bg-white px-3.5 text-xs text-slate-800 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          >
          <p class="mt-1.5 text-[11px] text-slate-400">
            Visible across audit logs and admin activity records.
          </p>
        </div>

        <!-- Email Address -->
        <div>
          <label
            for="profile-email"
            class="mb-1.5 block text-xs font-semibold text-slate-800"
          >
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
            >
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
        :disabled="!isDirty"
        class="inline-flex h-9 items-center gap-1.5 rounded-lg px-4 text-xs font-semibold transition-colors cursor-pointer disabled:cursor-not-allowed"
        :class="
          isDirty
            ? 'bg-blue-600 text-white hover:bg-blue-700 shadow-xs'
            : 'bg-slate-200/80 text-slate-600'
        "
        @click="handleSaveProfile"
      >
        <UIcon
          name="i-lucide-save"
          class="h-3.5 w-3.5"
        />
        <span>Save Profile</span>
      </button>
    </div>
  </section>
</template>
