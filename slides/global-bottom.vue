<template>
  <footer v-if="entry" class="material-footer">
    <a v-if="href" :href="href">{{ label }}</a>
    <span v-else>{{ label }}</span>
  </footer>
  <a v-if="frontmatter.materialsQr && materialsUrl && qr" class="materials-qr" :href="materialsUrl">
    <img :src="qr" alt="QR-код материалов вебинара" width="116" height="116">
    <span>Материалы вебинара</span>
  </a>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useNav } from '@slidev/client'
import materials from './material-links.json'

const { currentSlideRoute } = useNav()
const frontmatter = computed(() => currentSlideRoute.value?.meta?.slide?.frontmatter ?? {})
const entry = computed(() => {
  const key = frontmatter.value.material
  return typeof key === 'string' && Object.hasOwn(materials, key)
    ? materials[key as keyof typeof materials] : undefined
})
const label = computed(() => entry.value ? `${entry.value.kind} → ${entry.value.title}` : '')

function httpsUrl(source: string | undefined): URL | undefined {
  try {
    const url = new URL(source?.trim() || '')
    return url.protocol === 'https:' && !url.username && !url.password ? url : undefined
  } catch {
    return undefined
  }
}

const base = httpsUrl(import.meta.env.VITE_PUBLIC_MATERIALS_BASE_URL)
if (base) {
  base.pathname = base.pathname.replace(/\/$/, '') + '/'
  base.search = ''
  base.hash = ''
}
const materialsUrl = httpsUrl(import.meta.env.VITE_MATERIALS_URL)?.href
const qrValue = import.meta.env.VITE_MATERIALS_QR
const qr = /^data:image\/png;base64,[A-Za-z0-9+/=]+$/.test(qrValue ?? '') ? qrValue : undefined
const href = computed(() => base && entry.value ? new URL(entry.value.view, base).href : undefined)
</script>

<style scoped>
.material-footer {
  position: absolute;
  bottom: 24px;
  left: 36px;
  z-index: 20;
  padding: 6px 14px;
  border: 1px solid #70f5a5;
  border-radius: 8px;
  background: #082719;
  color: #f3fff7;
  font-size: 16px;
  font-weight: 600;
}
.material-footer a { color: inherit; text-decoration: underline; text-underline-offset: 3px; }
.materials-qr {
  position: absolute;
  bottom: 24px;
  right: 30px;
  display: grid;
  gap: 4px;
  justify-items: center;
  z-index: 20;
  background: #fff;
  color: #082719;
  border-radius: 6px;
  padding: 6px 8px;
  font-size: 12px;
  font-weight: 600;
}
.materials-qr img { image-rendering: pixelated; }
</style>
