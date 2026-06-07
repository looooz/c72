<template>
  <div class="tictactoe-game">
    <div class="game-header">
      <h3>⭕ 井字棋</h3>
      <div class="game-info">
        <span v-if="winner">
          <span v-if="winner === 'draw'">🤝 平局！</span>
          <span v-else-if="winner === 'player'">🎉 你赢了！</span>
          <span v-else>😢 你输了...</span>
        </span>
        <span v-else>
          当前: {{ currentPlayer === 'player' ? '❌ 你的回合' : '⭕ AI回合' }}
        </span>
      </div>
      <div class="score">
        <span>胜: {{ wins }}</span>
        <span>负: {{ losses }}</span>
        <span>平: {{ draws }}</span>
      </div>
    </div>

    <div class="board">
      <div
        v-for="(cell, idx) in board"
        :key="idx"
        class="cell"
        :class="{
          'player': cell === 'player',
          'ai': cell === 'ai',
          'winning': winningCells.includes(idx)
        }"
        @click="makeMove(idx)"
      >
        <span v-if="cell === 'player'" class="mark x">✕</span>
        <span v-else-if="cell === 'ai'" class="mark o">◯</span>
      </div>
    </div>

    <div class="game-actions">
      <button class="btn" @click="resetGame">🔄 重新开始</button>
      <button class="btn" @click="$emit('close')">❌ 返回</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const emit = defineEmits(['close', 'win'])

const WIN_COMBOS = [
  [0, 1, 2], [3, 4, 5], [6, 7, 8],
  [0, 3, 6], [1, 4, 7], [2, 5, 8],
  [0, 4, 8], [2, 4, 6]
]

const board = ref(Array(9).fill(null))
const currentPlayer = ref('player')
const winner = ref(null)
const winningCells = ref([])
const gameOver = ref(false)
const wins = ref(0)
const losses = ref(0)
const draws = ref(0)

const initBoard = () => {
  board.value = Array(9).fill(null)
  currentPlayer.value = 'player'
  winner.value = null
  winningCells.value = []
  gameOver.value = false
}

const checkWinner = (b) => {
  for (const combo of WIN_COMBOS) {
    const [a, b, c] = combo
    if (b[a] && b[a] === b[b] && b[a] === b[c]) {
      return { winner: b[a], cells: combo }
    }
  }
  if (b.every(cell => cell !== null)) {
    return { winner: 'draw', cells: [] }
  }
  return null
}

const makeMove = (idx) => {
  if (gameOver.value || board.value[idx] || currentPlayer.value !== 'player') return

  board.value[idx] = 'player'
  
  const result = checkWinner(board.value)
  if (result) {
    handleResult(result)
    return
  }

  currentPlayer.value = 'ai'
  setTimeout(aiMove, 400)
}

const aiMove = () => {
  if (gameOver.value) return

  const bestMove = findBestMove()
  if (bestMove !== -1) {
    board.value[bestMove] = 'ai'
    
    const result = checkWinner(board.value)
    if (result) {
      handleResult(result)
      return
    }
  }

  currentPlayer.value = 'player'
}

const findBestMove = () => {
  for (const combo of WIN_COMBOS) {
    const [a, b, c] = combo
    const cells = [board.value[a], board.value[b], board.value[c]]
    const aiCount = cells.filter(x => x === 'ai').length
    const emptyCount = cells.filter(x => x === null).length
    if (aiCount === 2 && emptyCount === 1) {
      if (board.value[a] === null) return a
      if (board.value[b] === null) return b
      if (board.value[c] === null) return c
    }
  }

  for (const combo of WIN_COMBOS) {
    const [a, b, c] = combo
    const cells = [board.value[a], board.value[b], board.value[c]]
    const playerCount = cells.filter(x => x === 'player').length
    const emptyCount = cells.filter(x => x === null).length
    if (playerCount === 2 && emptyCount === 1) {
      if (board.value[a] === null) return a
      if (board.value[b] === null) return b
      if (board.value[c] === null) return c
    }
  }

  if (board.value[4] === null) return 4

  const corners = [0, 2, 6, 8]
  const emptyCorners = corners.filter(i => board.value[i] === null)
  if (emptyCorners.length > 0) {
    return emptyCorners[Math.floor(Math.random() * emptyCorners.length)]
  }

  const empty = board.value.map((c, i) => c === null ? i : -1).filter(i => i !== -1)
  if (empty.length > 0) {
    return empty[Math.floor(Math.random() * empty.length)]
  }

  return -1
}

const handleResult = (result) => {
  gameOver.value = true
  winner.value = result.winner
  winningCells.value = result.cells

  if (result.winner === 'player') {
    wins.value++
    emit('win', 20)
  } else if (result.winner === 'ai') {
    losses.value++
  } else {
    draws.value++
  }
}

const resetGame = () => {
  initBoard()
}

onMounted(() => {
  initBoard()
})
</script>

<style scoped>
.tictactoe-game {
  text-align: center;
}

.game-header {
  margin-bottom: 20px;
}

.game-header h3 {
  color: var(--text-color);
  margin-bottom: 10px;
}

.game-info {
  font-size: 1.1em;
  color: var(--text-color);
  font-weight: bold;
  margin-bottom: 10px;
}

.score {
  display: flex;
  justify-content: center;
  gap: 20px;
  color: #666;
  font-size: 0.9em;
}

.board {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  max-width: 280px;
  margin: 0 auto 20px;
  background: var(--text-color);
  padding: 8px;
  border-radius: 15px;
  box-shadow: 4px 4px 0 var(--text-color);
}

.cell {
  aspect-ratio: 1;
  background: white;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2.5em;
  cursor: pointer;
  transition: all 0.2s;
}

.cell:hover:not(.player):not(.ai) {
  background: #f0f0f0;
}

.cell.winning {
  background: #c8e6c9;
  animation: pulse 0.5s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
}

.mark {
  font-weight: bold;
}

.mark.x {
  color: #ef5350;
}

.mark.o {
  color: #42a5f5;
}

.game-actions {
  display: flex;
  gap: 10px;
  justify-content: center;
}
</style>
