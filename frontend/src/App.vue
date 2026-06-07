<template>
  <div class="app-container">
    <router-view />
    
    <div v-if="store.message" class="toast">
      {{ store.message }}
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { usePetStore } from './stores/petStore'

const store = usePetStore()

onMounted(() => {
  store.fetchAll()
})
</script>

<style scoped>
.app-container {
  min-height: 100vh;
  width: 100%;
}

.toast {
  position: fixed;
  top: 20px;
  left: 50%;
  transform: translateX(-50%);
  background: var(--text-color);
  color: white;
  padding: 12px 24px;
  border-radius: 15px;
  z-index: 9999;
  font-weight: bold;
  box-shadow: 4px 4px 0 rgba(0,0,0,0.2);
  animation: slideDown 0.3s ease;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translate(-50%, -20px);
  }
  to {
    opacity: 1;
    transform: translate(-50%, 0);
  }
}
</style>
