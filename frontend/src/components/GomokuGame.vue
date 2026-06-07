<template>
  <div class="gomoku-game">
    <div class="game-header">
      <h3>⚫ 五子棋</h3>
      <div class="game-info">
        <span v-if="winner">
          <span v-if="winner === 'draw'">🤝 平局！</span>
          <span v-else-if="winner === 'player'">🎉 你赢了！</span>
          <span v-else>😢 你输了...</span>
        </span>
        <span v-else>
          当前: {{ currentPlayer === 'player' ? '⚫ 你的回合' : '⚪ AI思考中...' }}
        </span>
      </div>
    </div>

    <div class="board-container">
      <div class="board">
        <div
          v-for="(row, rowIdx) in board"
          :key="rowIdx"
          class="board-row"
        >
          <div
            v-for="(cell, colIdx) in row"
            :key="colIdx"
            class="cell"
            :class="{
              'player': cell === 'player',
              'ai': cell === 'ai',
              'last-move': lastMove?.row === rowIdx && lastMove?.col === colIdx
            }"
            @click="makeMove(rowIdx, colIdx)"
          >
            <span v-if="cell === 'player'" class="stone black"></span>
            <span v-else-if="cell === 'ai'" class="stone white"></span>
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
import { ref, onMounted, watch } from 'vue'

const emit = defineEmits(['close', 'win'])

const BOARD_SIZE = 10
const board = ref([])
const currentPlayer = ref('player')
const winner = ref(null)
const lastMove = ref(null)
const gameOver = ref(false)

const initBoard = () => {
  board.value = Array(BOARD_SIZE).fill(null).map(() => Array(BOARD_SIZE).fill(null))
  currentPlayer.value = 'player'
  winner.value = null
  lastMove.value = null
  gameOver.value = false
}

const checkWinner = (row, col, player) => {
  const directions = [
    [0, 1], [1, 0], [1, 1], [1, -1]
  ]

  for (const [dr, dc] of directions) {
    let count = 1
    for (let i = 1; i < 5; i++) {
      const nr = row + dr * i
      const nc = col + dc * i
      if (nr < 0 || nr >= BOARD_SIZE || nc < 0 || nc >= BOARD_SIZE) break
      if (board.value[nr][nc] !== player) break
      count++
    }
    for (let i = 1; i < 5; i++) {
      const nr = row - dr * i
      const nc = col - dc * i
      if (nr < 0 || nr >= BOARD_SIZE || nc < 0 || nc >= BOARD_SIZE) break
      if (board.value[nr][nc] !== player) break
      count++
    }
    if (count >= 5) return true
  }
  return false
}

const checkDraw = () => {
  return board.value.every(row => row.every(cell => cell !== null))
}

const makeMove = (row, col) => {
  if (gameOver.value || board.value[row][col] || currentPlayer.value !== 'player') return

  board.value[row][col] = 'player'
  lastMove.value = { row, col }

  if (checkWinner(row, col, 'player')) {
    winner.value = 'player'
    gameOver.value = true
    emit('win', 30)
    return
  }

  if (checkDraw()) {
    winner.value = 'draw'
    gameOver.value = true
    return
  }

  currentPlayer.value = 'ai'
  setTimeout(aiMove, 500)
}

const aiMove = () => {
  if (gameOver.value) return

  let bestScore = -Infinity
  let bestMove = null

  for (let r = 0; r < BOARD_SIZE; r++) {
    for (let c = 0; c < BOARD_SIZE; c++) {
      if (board.value[r][c] === null) {
        const score = evaluatePosition(r, c)
        if (score > bestScore) {
          bestScore = score
          bestMove = { row: r, col: c }
        }
      }
    }
  }

  if (!bestMove) {
    for (let r = 0; r < BOARD_SIZE; r++) {
      for (let c = 0; c < BOARD_SIZE; c++) {
        if (board.value[r][c] === null) {
          bestMove = { row: r, col: c }
          break
        }
      }
      if (bestMove) break
    }
  }

  if (bestMove) {
    board.value[bestMove.row][bestMove.col] = 'ai'
    lastMove.value = bestMove

    if (checkWinner(bestMove.row, bestMove.col, 'ai')) {
      winner.value = 'ai'
      gameOver.value = true
      return
    }

    if (checkDraw()) {
      winner.value = 'draw'
      gameOver.value = true
      return
    }
  }

  currentPlayer.value = 'player'
}

const evaluatePosition = (row, col) => {
  let score = 0
  const center = BOARD_SIZE / 2
  score += (center - Math.abs(row - center)) * 2
  score += (center - Math.abs(col - center)) * 2

  board.value[row][col] = 'ai'
  if (checkWinner(row, col, 'ai')) score += 1000
  board.value[row][col] = null

  board.value[row][col] = 'player'
  if (checkWinner(row, col, 'player')) score += 800
  board.value[row][col] = null

  return score
}

const resetGame = () => {
  initBoard()
}

onMounted(() => {
  initBoard()
})
</script>

<style scoped>
.gomoku-game {
  text-align: center;
}

.game-header {
  margin-bottom: 15px;
}

.game-header h3 {
  color: var(--text-color);
  margin-bottom: 10px;
}

.game-info {
  font-size: 1.1em;
  color: var(--text-color);
  font-weight: bold;
}

.board-container {
  display: flex;
  justify-content: center;
  margin-bottom: 20px;
}

.board {
  display: inline-block;
  background: #deb887;
  padding: 10px;
  border: 4px solid var(--text-color);
  border-radius: 10px;
  box-shadow: 4px 4px 0 var(--text-color);
}

.board-row {
  display: flex;
}

.cell {
  width: 30px;
  height: 30px;
  border: 1px solid #8b4513;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  position: relative;
  background: #deb887;
}

.cell:hover {
  background: #d2a679;
}

.stone {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  display: block;
}

.stone.black {
  background: radial-gradient(circle at 30% 30%, #666, #000);
  box-shadow: 2px 2px 4px rgba(0,0,0,0.4);
}

.stone.white {
  background: radial-gradient(circle at 30% 30%, #fff, #ccc);
  box-shadow: 2px 2px 4px rgba(0,0,0,0.3);
}

.last-move::after {
  content: '';
  position: absolute;
  width: 8px;
  height: 8px;
  background: #ff0000;
  border-radius: 50%;
}

.game-actions {
  display: flex;
  gap: 10px;
  justify-content: center;
}

@media (max-width: 500px) {
  .cell {
    width: 24px;
    height: 24px;
  }
  
  .stone {
    width: 18px;
    height: 18px;
  }
}
</style>
