<template>
  <div class="pet-select-page">
    <div class="header">
      <h1 class="pixel-text">🎮 选择你的宠物 🎮</h1>
      <p class="subtitle">选择一只可爱的宠物开始你的养成之旅吧！</p>
    </div>

    <div class="pet-grid">
      <div
        v-for="(pet, key) in store.petTypes"
        :key="key"
        class="pet-card card"
        :class="{ selected: selectedType === key }"
        @click="selectedType = key"
      >
        <div class="pet-emoji">{{ pet.emoji }}</div>
        <h3>{{ pet.name }}</h3>
        <div class="colors">
          <span
            v-for="color in pet.colors"
            :key="color"
            class="color-dot"
            :title="color"
          ></span>
        </div>
      </div>
    </div>

    <div v-if="selectedType" class="name-input card">
      <h3>给你的宠物起个名字吧</h3>
      <input
        v-model="petName"
        type="text"
        placeholder="输入宠物名字..."
        maxlength="10"
        class="name-field"
      />
      <div class="color-select">
        <p>选择颜色：</p>
        <div class="color-options">
          <button
            v-for="color in store.petTypes[selectedType].colors"
            :key="color"
            class="color-btn"
            :class="{ active: selectedColor === color }"
            @click="selectedColor = color"
          >
            {{ color }}
          </button>
        </div>
      </div>
      <button class="btn btn-primary" @click="createPet" :disabled="!petName.trim()">
        ✨ 创建宠物 ✨
      </button>
    </div>

    <div class="back-btn">
      <button class="btn" @click="$router.push('/')">
        ← 返回
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { usePetStore } from '../stores/petStore'

const store = usePetStore()
const router = useRouter()

const selectedType = ref(null)
const petName = ref('')
const selectedColor = ref('')

onMounted(() => {
  if (!store.petTypes || Object.keys(store.petTypes).length === 0) {
    store.fetchPetTypes()
  }
})

const createPet = async () => {
  if (!selectedType.value || !petName.value.trim()) return
  
  const color = selectedColor.value || store.petTypes[selectedType.value].colors[0]
  const success = await store.createPet(selectedType.value, petName.value.trim(), color)
  
  if (success) {
    router.push('/')
  }
}
</script>

<style scoped>
.pet-select-page {
  max-width: 900px;
  margin: 0 auto;
  padding: 30px 20px;
  text-align: center;
}

.header {
  margin-bottom: 40px;
}

.header h1 {
  font-size: 2.5em;
  color: var(--text-color);
  margin-bottom: 10px;
}

.subtitle {
  color: #8d6e63;
  font-size: 1.1em;
}

.pet-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.pet-card {
  cursor: pointer;
  transition: all 0.2s;
  text-align: center;
}

.pet-card:hover {
  transform: translateY(-5px);
}

.pet-card.selected {
  border-color: var(--primary-color);
  background: #fff3e0;
}

.pet-emoji {
  font-size: 4em;
  margin-bottom: 10px;
}

.pet-card h3 {
  color: var(--text-color);
  margin-bottom: 10px;
}

.colors {
  display: flex;
  justify-content: center;
  gap: 8px;
}

.color-dot {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  border: 2px solid var(--text-color);
  background: linear-gradient(135deg, #ffb74d, #ff8a65);
}

.name-input {
  max-width: 400px;
  margin: 0 auto 30px;
}

.name-input h3 {
  color: var(--text-color);
  margin-bottom: 15px;
}

.name-field {
  width: 100%;
  padding: 12px;
  font-size: 1.1em;
  border: 3px solid var(--text-color);
  border-radius: 12px;
  font-family: inherit;
  margin-bottom: 15px;
  text-align: center;
}

.color-select {
  margin-bottom: 20px;
}

.color-select p {
  color: var(--text-color);
  margin-bottom: 10px;
}

.color-options {
  display: flex;
  gap: 10px;
  justify-content: center;
  flex-wrap: wrap;
}

.color-btn {
  padding: 8px 16px;
  border: 2px solid var(--text-color);
  border-radius: 10px;
  background: white;
  cursor: pointer;
  font-family: inherit;
  font-weight: bold;
}

.color-btn.active {
  background: var(--primary-color);
  color: white;
}

.back-btn {
  margin-top: 20px;
}
</style>
