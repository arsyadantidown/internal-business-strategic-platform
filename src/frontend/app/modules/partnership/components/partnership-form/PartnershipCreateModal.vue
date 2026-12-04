<script setup lang="ts">
import { computed, ref } from 'vue'

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'submit', payload: Record<string, unknown>): void
}>()

const toast = useToast()

const isOpen = ref(false)
const currentStep = ref(2)

const steps = [
  { value: 0, title: 'Profil Perusahaan', description: 'Data perusahaan mitra' },
  { value: 1, title: 'Bidang Keahlian', description: 'Keahlian dan solusi' },
  { value: 2, title: 'Berkas Legalitas', description: 'Dokumen legalitas' },
  { value: 3, title: 'Review & Submit', description: 'Tinjau dan kirim' }
]

const stepperValue = computed({
  get: () => currentStep.value,
  set: (value: string | number | undefined) => {
    if (typeof value === 'number') currentStep.value = value
  }
})

const createEmptyDocument = () => ({
  name: '',
  type: '',
  issueDate: '',
  expiryDate: ''
})

const form = ref({
  companyName: '',
  category: '',
  partnerType: '',
  industry: '',
  location: '',
  website: '',
  expertise: [] as string[],
  solutions: '',
  legalDocs: [createEmptyDocument()]
})

const categoryOptions = [
  { label: 'Technology Partner', value: 'Technology Partner' },
  { label: 'Channel Partner', value: 'Channel Partner' },
  { label: 'Service Partner', value: 'Service Partner' },
  { label: 'Marketing Partner', value: 'Marketing Partner' }
]

const partnerTypeOptions = [
  { label: 'Strategic Partner', value: 'Strategic Partner' },
  { label: 'Implementation Partner', value: 'Implementation Partner' },
  { label: 'Consulting Partner', value: 'Consulting Partner' },
  { label: 'Reseller', value: 'Reseller' },
  { label: 'Technology Provider', value: 'Technology Provider' },
  { label: 'Other', value: 'Other' }
]

const industryOptions = [
  { label: 'Financial Services', value: 'Financial Services' },
  { label: 'Manufacturing', value: 'Manufacturing' },
  { label: 'Retail and Wholesale Trade', value: 'Retail and Wholesale Trade' },
  { label: 'Healthcare', value: 'Healthcare' },
  { label: 'Government', value: 'Government' },
  { label: 'Information Technology (IT) and Software', value: 'Information Technology (IT) and Software' },
  { label: 'Telecommunications', value: 'Telecommunications' },
  { label: 'Transportation and Logistics', value: 'Transportation and Logistics' }
]

const locationOptions = [
  { label: 'Jakarta, Indonesia', value: 'Jakarta, Indonesia' },
  { label: 'Bandung, Indonesia', value: 'Bandung, Indonesia' },
  { label: 'Surabaya, Indonesia', value: 'Surabaya, Indonesia' },
  { label: 'Singapore', value: 'Singapore' }
]

const expertiseOptions = [
  { label: 'Cloud Platform', value: 'Cloud Platform' },
  { label: 'Data Analytics', value: 'Data Analytics' },
  { label: 'AI & Machine Learning', value: 'AI & Machine Learning' },
  { label: 'Network Solution', value: 'Network Solution' },
  { label: 'IoT Solution', value: 'IoT Solution' },
  { label: 'Cybersecurity', value: 'Cybersecurity' },
  { label: 'Digital Transformation', value: 'Digital Transformation' },
  { label: 'Business Consulting', value: 'Business Consulting' },
  { label: 'Industrial Automation', value: 'Industrial Automation' },
  { label: 'System Integration', value: 'System Integration' }
]

const docTypeOptions = [
  { label: 'Akta Pendirian', value: 'Akta Pendirian' },
  { label: 'NPWP', value: 'NPWP' },
  { label: 'SIUP/TDP/NIB', value: 'SIUP/TDP/NIB' },
  { label: 'Sertifikasi', value: 'Sertifikasi' },
  { label: 'Lainnya', value: 'Lainnya' }
]

const fieldBase
  = 'h-[42px] w-full rounded-lg border border-slate-300 bg-white px-3 text-sm text-slate-900 shadow-sm transition-colors placeholder:text-slate-400 focus:border-primary focus:ring-2 focus:ring-primary/20 focus:outline-none disabled:cursor-not-allowed disabled:opacity-60'

const inputUi = {
  base: fieldBase
}

const selectUi = {
  base: `${fieldBase} pr-9`,
  content: 'rounded-lg border border-slate-200 shadow-lg',
  placeholder: 'text-slate-400'
}

const textareaUi = {
  base: 'w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 shadow-sm transition-colors placeholder:text-slate-400 focus:border-primary focus:ring-2 focus:ring-primary/20 focus:outline-none disabled:cursor-not-allowed disabled:opacity-60'
}

const formFieldUi = {
  label: 'text-sm font-medium text-slate-700',
  container: 'mt-2'
}

const stepperUi = {
  root: 'w-full',
  header: 'w-full items-start',
  item: 'min-w-0',
  container: 'flex justify-center',
  trigger:
    'relative z-10 size-10 rounded-full bg-slate-100 font-semibold ring-4 ring-white transition-colors',
  indicator: 'flex items-center justify-center',
  separator:
    'start-[calc(50%+24px)] end-[calc(-50%+24px)] top-[calc(50%-1px)] h-0.5 bg-slate-200 group-data-[disabled]:opacity-100',
  wrapper: 'mt-3',
  title: 'text-sm',
  description: 'mt-1 hidden text-xs sm:block'
}

const modalUi = {
  content:
    'w-[calc(100vw-2rem)] max-w-[840px] divide-y-0 overflow-hidden rounded-2xl bg-white shadow-2xl ring-1 ring-slate-200',
  header: 'shrink-0 p-0',
  body: 'min-h-0 flex-1 overflow-y-auto p-0',
  footer: 'shrink-0 p-0'
}

const stepValid = computed(() => {
  if (currentStep.value === 0) {
    return !!(
      form.value.companyName
      && form.value.category
      && form.value.partnerType
      && form.value.industry
      && form.value.location
    )
  }
  if (currentStep.value === 1) {
    return form.value.expertise.length > 0
  }
  if (currentStep.value === 2) {
    return true
  }
  if (currentStep.value === 3) {
    return true
  }
  return false
})

const addDocument = () => {
  form.value.legalDocs.push(createEmptyDocument())
}

const nextStep = () => {
  if (!stepValid.value) {
    toast.add({ title: 'Validasi', description: 'Lengkapi field wajib pada langkah ini.', color: 'warning' })
    return
  }
  if (currentStep.value < steps.length - 1) currentStep.value++
}

const prevStep = () => {
  if (currentStep.value > 0) currentStep.value--
}

const open = () => {
  isOpen.value = true
  currentStep.value = 2
  form.value = {
    companyName: '',
    category: '',
    partnerType: '',
    industry: '',
    location: '',
    website: '',
    expertise: [],
    solutions: '',
    legalDocs: [createEmptyDocument()]
  }
}

const close = () => {
  isOpen.value = false
  emit('close')
}

const saveDraft = () => {
  emit('submit', { ...form.value, status: 'Draft' })
  toast.add({ title: 'Berhasil', description: 'Mitra berhasil disimpan sebagai Draft.', color: 'success' })
  close()
}

defineExpose({ open })
</script>

<template>
  <UModal
    v-model:open="isOpen"
    :ui="modalUi"
  >
    <template #header>
      <div class="flex w-full items-start justify-between gap-4 border-b border-slate-100 px-8 py-6">
        <div class="min-w-0">
          <h2 class="text-2xl font-semibold tracking-tight text-slate-900">
            Tambah Mitra Baru
          </h2>
          <p class="mt-1 text-sm text-slate-500">
            Form multi-step untuk pendaftaran mitra
          </p>
        </div>
        <UButton
          icon="i-lucide-x"
          color="neutral"
          variant="ghost"
          size="sm"
          aria-label="Tutup"
          class="shrink-0 text-slate-400 hover:text-slate-600"
          @click="close"
        />
      </div>
    </template>

    <template #body>
      <div class="px-8 pt-6 pb-10">
        <div class="relative">
          <div
            class="pointer-events-none absolute top-5 left-0 hidden h-0.5 w-[calc(12.5%-24px)] rounded-full bg-primary sm:block"
          />
          <div
            class="pointer-events-none absolute top-5 right-0 hidden h-0.5 w-[calc(12.5%-24px)] rounded-full bg-slate-200 sm:block"
          />

          <UStepper
            v-model="stepperValue"
            :items="steps"
            orientation="horizontal"
            disabled
            :ui="stepperUi"
          >
            <template #indicator="{ item }">
              <UIcon
                v-if="item.value < currentStep"
                name="i-lucide-check"
                class="size-5 text-white"
              />
              <span
                v-else
                class="text-sm font-semibold"
              >
                {{ item.value + 1 }}
              </span>
            </template>

            <template #title="{ item }">
              <span
                :class="
                  item.value === steps.length - 1
                    ? 'font-medium text-slate-500'
                    : 'font-semibold text-slate-800'
                "
              >
                {{ item.title }}
              </span>
            </template>

            <template #description="{ item }">
              <span :class="item.value === steps.length - 1 ? 'text-slate-400' : 'text-slate-500'">
                {{ item.description }}
              </span>
            </template>
          </UStepper>
        </div>

        <div
          v-if="currentStep === 0"
          class="mt-10 space-y-6"
        >
          <UFormField
            label="Nama Perusahaan"
            required
            :ui="formFieldUi"
          >
            <UInput
              v-model="form.companyName"
              placeholder="Masukkan nama perusahaan"
              variant="none"
              :ui="inputUi"
            />
          </UFormField>

          <div class="grid grid-cols-1 gap-x-6 gap-y-4 sm:grid-cols-2">
            <UFormField
              label="Kategori"
              required
              :ui="formFieldUi"
            >
              <USelect
                v-model="form.category"
                :items="categoryOptions"
                placeholder="Pilih kategori"
                variant="none"
                :ui="selectUi"
              />
            </UFormField>

            <UFormField
              label="Tipe Mitra"
              required
              :ui="formFieldUi"
            >
              <USelect
                v-model="form.partnerType"
                :items="partnerTypeOptions"
                placeholder="Pilih tipe mitra"
                variant="none"
                :ui="selectUi"
              />
            </UFormField>

            <UFormField
              label="Industri"
              required
              :ui="formFieldUi"
            >
              <USelect
                v-model="form.industry"
                :items="industryOptions"
                placeholder="Pilih industri"
                variant="none"
                :ui="selectUi"
              />
            </UFormField>

            <UFormField
              label="Lokasi"
              required
              :ui="formFieldUi"
            >
              <USelect
                v-model="form.location"
                :items="locationOptions"
                placeholder="Pilih lokasi"
                variant="none"
                :ui="selectUi"
              />
            </UFormField>
          </div>

          <UFormField
            label="Website"
            :ui="formFieldUi"
          >
            <UInput
              v-model="form.website"
              placeholder="https://example.com"
              variant="none"
              :ui="inputUi"
            />
          </UFormField>

          <div class="flex items-start gap-3 rounded-xl border border-blue-100 bg-blue-50/70 px-5 py-4">
            <div class="flex size-9 shrink-0 items-center justify-center rounded-full bg-white text-primary shadow-sm">
              <UIcon
                name="i-lucide-hash"
                class="size-4"
              />
            </div>
            <div>
              <p class="text-sm font-semibold text-slate-800">
                Partnership Code
              </p>
              <p class="mt-0.5 text-xs leading-relaxed text-slate-500">
                Akan dibuat otomatis oleh sistem setelah mitra disimpan.
              </p>
            </div>
          </div>
        </div>

        <div
          v-else-if="currentStep === 1"
          class="mt-10 space-y-6"
        >
          <UFormField
            label="Bidang Keahlian"
            required
            :ui="formFieldUi"
          >
            <USelect
              v-model="form.expertise"
              :items="expertiseOptions"
              multiple
              placeholder="Pilih keahlian"
              variant="none"
              :ui="selectUi"
            />
            <p class="mt-2 text-xs text-slate-400">
              Pilih satu atau lebih bidang keahlian.
            </p>
          </UFormField>

          <UFormField
            label="Solusi yang Ditawarkan"
            :ui="formFieldUi"
          >
            <UTextarea
              v-model="form.solutions"
              :rows="5"
              placeholder="Deskripsikan solusi yang ditawarkan"
              variant="none"
              :ui="textareaUi"
            />
          </UFormField>
        </div>

        <div
          v-else-if="currentStep === 2"
          class="mt-10 space-y-6"
        >
          <div class="space-y-4">
            <div
              v-for="(doc, index) in form.legalDocs"
              :key="index"
              class="grid grid-cols-1 gap-x-6 gap-y-4 sm:grid-cols-2"
            >
              <UFormField
                label="Nama Dokumen"
                :ui="formFieldUi"
              >
                <UInput
                  v-model="doc.name"
                  placeholder="Nama dokumen"
                  variant="none"
                  :ui="inputUi"
                />
              </UFormField>

              <UFormField
                label="Jenis Dokumen"
                :ui="formFieldUi"
              >
                <USelect
                  v-model="doc.type"
                  :items="docTypeOptions"
                  placeholder="Pilih jenis"
                  variant="none"
                  :ui="selectUi"
                />
              </UFormField>

              <UFormField
                label="Tanggal Terbit"
                :ui="formFieldUi"
              >
                <UInput
                  v-model="doc.issueDate"
                  type="date"
                  variant="none"
                  :ui="inputUi"
                />
              </UFormField>

              <UFormField
                label="Tanggal Berakhir"
                :ui="formFieldUi"
              >
                <UInput
                  v-model="doc.expiryDate"
                  type="date"
                  variant="none"
                  :ui="inputUi"
                />
              </UFormField>
            </div>
          </div>

          <UButton
            color="primary"
            variant="outline"
            icon="i-lucide-plus"
            label="Tambah Dokumen"
            class="h-[34px] px-4 text-sm font-medium"
            @click="addDocument"
          />
        </div>

        <div
          v-else-if="currentStep === 3"
          class="mt-10 space-y-5"
        >
          <div class="rounded-2xl border border-slate-200 bg-white p-5">
            <div class="flex items-center gap-2.5">
              <div class="flex size-9 items-center justify-center rounded-xl bg-blue-50 text-primary">
                <UIcon
                  name="i-lucide-building-2"
                  class="size-4"
                />
              </div>
              <h3 class="text-base font-semibold text-slate-900">
                Profil Perusahaan
              </h3>
            </div>
            <dl class="mt-5 grid gap-x-6 gap-y-4 sm:grid-cols-2">
              <div>
                <dt class="text-[11px] font-semibold tracking-[0.08em] text-slate-400 uppercase">
                  Nama Perusahaan
                </dt>
                <dd class="mt-1.5 text-sm font-medium text-slate-700">
                  {{ form.companyName || '-' }}
                </dd>
              </div>
              <div>
                <dt class="text-[11px] font-semibold tracking-[0.08em] text-slate-400 uppercase">
                  Kategori
                </dt>
                <dd class="mt-1.5 text-sm font-medium text-slate-700">
                  {{ form.category || '-' }}
                </dd>
              </div>
              <div>
                <dt class="text-[11px] font-semibold tracking-[0.08em] text-slate-400 uppercase">
                  Tipe Mitra
                </dt>
                <dd class="mt-1.5 text-sm font-medium text-slate-700">
                  {{ form.partnerType || '-' }}
                </dd>
              </div>
              <div>
                <dt class="text-[11px] font-semibold tracking-[0.08em] text-slate-400 uppercase">
                  Industri
                </dt>
                <dd class="mt-1.5 text-sm font-medium text-slate-700">
                  {{ form.industry || '-' }}
                </dd>
              </div>
              <div>
                <dt class="text-[11px] font-semibold tracking-[0.08em] text-slate-400 uppercase">
                  Lokasi
                </dt>
                <dd class="mt-1.5 text-sm font-medium text-slate-700">
                  {{ form.location || '-' }}
                </dd>
              </div>
              <div>
                <dt class="text-[11px] font-semibold tracking-[0.08em] text-slate-400 uppercase">
                  Website
                </dt>
                <dd class="mt-1.5 text-sm font-medium text-slate-700">
                  {{ form.website || '-' }}
                </dd>
              </div>
            </dl>
          </div>

          <div class="rounded-2xl border border-slate-200 bg-white p-5">
            <div class="flex items-center gap-2.5">
              <div class="flex size-9 items-center justify-center rounded-xl bg-blue-50 text-primary">
                <UIcon
                  name="i-lucide-badge-check"
                  class="size-4"
                />
              </div>
              <h3 class="text-base font-semibold text-slate-900">
                Bidang Keahlian
              </h3>
            </div>
            <dl class="mt-5 grid gap-x-6 gap-y-4 sm:grid-cols-2">
              <div>
                <dt class="text-[11px] font-semibold tracking-[0.08em] text-slate-400 uppercase">
                  Keahlian
                </dt>
                <dd class="mt-1.5 text-sm font-medium text-slate-700">
                  {{ form.expertise.join(', ') || '-' }}
                </dd>
              </div>
              <div class="sm:col-span-2">
                <dt class="text-[11px] font-semibold tracking-[0.08em] text-slate-400 uppercase">
                  Solusi
                </dt>
                <dd class="mt-1.5 text-sm leading-relaxed font-medium text-slate-700">
                  {{ form.solutions || '-' }}
                </dd>
              </div>
            </dl>
          </div>

          <div class="rounded-2xl border border-slate-200 bg-white p-5">
            <div class="flex items-center gap-2.5">
              <div class="flex size-9 items-center justify-center rounded-xl bg-blue-50 text-primary">
                <UIcon
                  name="i-lucide-files"
                  class="size-4"
                />
              </div>
              <h3 class="text-base font-semibold text-slate-900">
                Berkas Legalitas
              </h3>
            </div>
            <p
              v-if="!form.legalDocs.filter((doc) => doc.name || doc.type).length"
              class="mt-4 text-sm text-slate-500"
            >
              Tidak ada dokumen
            </p>
            <div
              v-else
              class="mt-4 space-y-3"
            >
              <div
                v-for="(doc, index) in form.legalDocs.filter((item) => item.name || item.type)"
                :key="index"
                class="flex items-start gap-3 rounded-xl border border-slate-100 bg-slate-50/70 px-4 py-3"
              >
                <UIcon
                  name="i-lucide-file-text"
                  class="mt-0.5 size-4 shrink-0 text-primary"
                />
                <div class="min-w-0">
                  <p class="truncate text-sm font-semibold text-slate-700">
                    {{ doc.name || '-' }}
                  </p>
                  <p class="mt-0.5 text-xs text-slate-500">
                    {{ doc.type || '-' }} - Terbit: {{ doc.issueDate || '-' }}, Berakhir: {{ doc.expiryDate || '-' }}
                  </p>
                </div>
              </div>
            </div>
          </div>

          <div class="flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 px-5 py-4">
            <UIcon
              name="i-lucide-info"
              class="mt-0.5 size-4 shrink-0 text-amber-600"
            />
            <p class="text-sm leading-relaxed font-medium text-amber-700">
              Status awal: Draft. Mitra dapat diaktifkan setelah proses verifikasi selesai.
            </p>
          </div>

          <div class="flex items-start gap-3 rounded-xl border border-blue-100 bg-blue-50/70 px-5 py-4">
            <UIcon
              name="i-lucide-hash"
              class="mt-0.5 size-4 shrink-0 text-primary"
            />
            <p class="text-sm leading-relaxed font-medium text-slate-700">
              Partnership Code akan dibuat otomatis oleh sistem setelah mitra disimpan.
            </p>
          </div>
        </div>
      </div>
    </template>

    <template #footer>
      <div class="flex w-full items-center justify-between border-t border-slate-100 px-8 py-5">
        <UButton
          variant="ghost"
          color="neutral"
          label="Back"
          class="h-[42px] px-4 text-sm font-medium text-slate-600"
          :disabled="currentStep === 0"
          @click="prevStep"
        />

        <div class="flex items-center gap-3">
          <UButton
            variant="outline"
            color="neutral"
            label="Save as Draft"
            class="h-[42px] px-5 text-sm font-medium"
            @click="saveDraft"
          />

          <UButton
            v-if="currentStep < steps.length - 1"
            color="primary"
            variant="solid"
            label="Next"
            class="h-[42px] px-6 text-sm font-medium"
            @click="nextStep"
          />
          <UButton
            v-else
            color="primary"
            variant="solid"
            icon="i-lucide-check"
            label="Submit"
            class="h-[42px] px-6 text-sm font-medium"
            @click="saveDraft"
          />
        </div>
      </div>
    </template>
  </UModal>
</template>
