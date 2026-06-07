<template>
  <div class="match-game">
    <div class="game-header">
      <h3>🃏 记忆翻牌</h3>
      <div class="game-stats">
        <span>⏱️ {{ time }}s</span>
        <span>🎯 步数: {{ moves }}</span>
        <span>✅ 配对: {{ matched }}/{{ totalPairs }}</span>
      </div>
      <div v-if="gameWon" class="win-message">
        🎉 恭喜通关！用了 {{ moves }} 步，{{ time }} 秒！
      </div>
    </div>

    <div class="cards-grid">
      <div
        v-for="(card, idx) in cards"
        :key="idx"
        class="card-wrapper"
        @click="flipCard(idx)"
      >
        <div
          class="card"
          :class="{
            'flipped': card.flipped || card.matched,
            'matched': card.matched
          }"
        >
          <div class="card-front">
            <span class="card-emoji">{{ card.emoji }}</span>
          </div>
          <div class="card-back">
            <span class="question">❓</span>
          </div>
        </div>
      </div>
    </div>

    <div class="game-actions">
      <button class="btn" @click="resetGame">🔄 重新开始</button>
      <button class="btn" @click="$emit('close')">❌ 返回</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const emit = defineEmits(['close', 'win'])

const EMOJIS = ['🐶', '🐱', '🐰', '🦊', '🐻', '🐼', '🐨', '🦁']
const totalPairs = ref(8)
const cards = ref([])
const flippedCards = ref([])
const matched = ref(0)
const moves = ref(0)
const time = ref(0)
const gameWon = ref(false)
const isProcessing = ref(false)
let timer = null

const initGame = () => {
  const gameEmojis = EMOJIS.slice(0, totalPairs.value)
  const cardPairs = [...gameEmojis, ...gameEmojis]
  
  for (let i = cardPairs.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[cardPairs[i], cardPairs[j]] = [cardPairs[j], cardPairs[i]]
  }

  cards.value = cardPairs.map((emoji, idx) => ({
    id: idx,
    emoji,
    flipped: false,
    matched: false
  }))

  flippedCards.value = []
  matched.value = 0
  moves.value = 0
  time.value = 0
  gameWon.value = false
  isProcessing.value = false

  if (timer) clearInterval(timer)
  timer = setInterval(() => {
    if (!gameWon.value) {
      time.value++
    }
  }, 1000)
}

const flipCard = (idx) => {
  if (isProcessing.value || gameWon.value) return
  if (cards.value[idx].flipped || cards.value[idx].matched) return
  if (flippedCards.value.length >= 2) return

  cards.value[idx].flipped = true
  flippedCards.value.push(idx)

  if (flippedCards.value.length === 2) {
    moves.value++
    isProcessing.value = true

    const [first, second] = flippedCards.value
    if (cards.value[first].emoji === cards.value[second].emoji) {
      setTimeout(() => {
        cards.value[first].matched = true
        cards.value[second].matched = true
        matched.value++
        flippedCards.value = []
        isProcessing.value = false

        if (matched.value === totalPairs.value) {
          gameWon.value = true
          if (timer) clearInterval(timer)
          const reward = Math.max(10, 50 - moves.value)
          emit('win', reward)
        }
      }, 500)
    } else {
      setTimeout(() => {
        cards.value[first].flipped = false
        cards.value[second].flipped = false
        flippedCards.value = []
        isProcessing.value = false
      }, 1000)
    }
  }
}

const resetGame = () => {
  initGame()
}

onMounted(() => {
  initGame()
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style scoped>
.match-game {
  text-align: center;
}

.game-header {
  margin-bottom: 20px;
}

.game-header h3 {
  color: var(--text-color);
  margin-bottom: 10px;
}

.game-stats {
  display: flex;
  justify-content: center;
  gap: 20px;
  color: var(--text-color);
  font-weight: bold;
  margin-bottom: 10px;
}

.win-message {
  background: linear-gradient(135deg, #66bb6a, #43a047);
  color: white;
  padding: 10px 20px;
  border-radius: 15px;
  font-weight: bold;
  animation: bounce 0.5s ease infinite;
  display: inline-block;
}

.cards-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
  max-width: 400px;
  margin: 0 auto 20px;
}

.card-wrapper {
  aspect-ratio: 1;
  perspective: 1000px;
  cursor: pointer;
}

.card {
  width: 100%;
  height: 100%;
  position: relative;
  transform-style: preserve-3d;
  transition: transform 0.4s;
}

.card.flipped {
  transform: rotateY(180deg);
}

.card-front,
.card-back {
  position: absolute;
  width: 100%;
  height: 100%;
  backface-visibility: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 3px solid var(--text-color);
  border-radius: 12px;
  box-shadow: 3px 3px 0 var(--text-color);
}

.card-front {
  background: white;
  transform: rotateY(180deg);
}

.card-back {
  background: linear-gradient(135deg, #ff9a9e, #fecfef);
}

.card-emoji {
  font-size: 2em;
}

.question {
  font-size: 1.8em;
}

.card.matched .card-front {
  background: #c8e6c9;
}

.game-actions {
  display: flex;
  gap: 10px;
  justify-content: center;
}

@media (max-width: 400px) {
  .cards-grid {
    gap: 8px;
  }
  
  .card-emoji {
    font-size: 1.5em;
  }
  
  .question {
    font-size: 1.3em;
  }
}
</style>
