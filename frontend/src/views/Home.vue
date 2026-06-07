<template>
  <div class="home-page">
    <div class="top-bar">
      <div class="coins-display">
        <span class="coin-icon">💰</span>
        <span class="coins">{{ store.player.coins }}</span>
      </div>
      <div class="top-buttons">
        <button class="btn btn-warning" @click="doCheckin()">
          📅 签到
        </button>
        <button class="btn btn-primary" @click="advanceDay">
          ⏩ 快进一天
        </button>
        <button
          class="btn btn-success"
          @click="showGameModal = true"
          :disabled="store.activePet?.stage === 'egg'"
        >
          🎮 小游戏
        </button>
      </div>
    </div>

    <div v-if="!store.activePet" class="no-pet card">
      <h2>你还没有宠物哦！</h2>
      <p>快去领养一只可爱的宠物吧~</p>
      <button class="btn btn-primary" @click="$router.push('/select')">
        🎉 领养宠物
      </button>
    </div>

    <div v-else class="game-container">
      <div class="pet-switcher">
        <div
          v-for="pet in store.pets"
          :key="pet.id"
          class="pet-tab"
          :class="{ active: pet.is_active }"
          @click="switchPet(pet.id)"
        >
          <span class="tab-emoji">{{ pet.emoji }}</span>
          <span class="tab-name">{{ pet.name }}</span>
          <span class="tab-delete" @click.stop="confirmDelete(pet)" title="放生宠物">✕</span>
        </div>
        <button
          v-if="store.pets.length < 3"
          class="add-pet-btn"
          @click="$router.push('/select')"
          title="领养新宠物"
        >
          +
        </button>
      </div>

      <div class="room" :style="roomStyle">
        <div v-if="store.activePet.cleanliness < 20" class="fly effect">
          🪰
        </div>
        
        <div class="pet-display" @click="petClick">
          <div class="mood-bubble" v-if="store.activePet.mood">
            {{ store.activePet.stage === 'egg' ? '🥚✨' : store.activePet.mood.emoji }}
          </div>
          <div v-if="store.activePet.stage === 'egg'" class="hatch-hint">
            点击蛋蛋加速孵化！剩余 {{ Math.max(0, (1 - store.activePet.age).toFixed(1)) }} 天
          </div>
          <div
            class="pet-emoji"
            :class="{
              'animate-bounce': isHappy,
              'animate-wiggle': isPlaying,
              'animate-float': store.activePet.is_sleeping,
              'sick': store.activePet.health < 50
            }"
          >
            {{ store.activePet.is_sleeping ? '😴' : store.activePet.emoji }}
          </div>
          <div class="pet-info">
            <h2>{{ store.activePet.name }}</h2>
            <p class="stage">{{ store.activePet.stage_name }} · {{ store.activePet.color }}</p>
            <p class="age">年龄: {{ store.activePet.age.toFixed(1) }} 天</p>
          </div>
        </div>
      </div>

      <div class="stats-panel card">
        <div class="stat-item">
          <span class="stat-label">🍖 饥饿</span>
          <div class="stat-bar">
            <div
              class="stat-fill"
              :style="{
                width: store.activePet.hunger + '%',
                background: getStatColor(store.activePet.hunger)
              }"
            ></div>
          </div>
          <span class="stat-value">{{ Math.round(store.activePet.hunger) }}</span>
        </div>

        <div class="stat-item">
          <span class="stat-label">🛁 清洁</span>
          <div class="stat-bar">
            <div
              class="stat-fill"
              :style="{
                width: store.activePet.cleanliness + '%',
                background: getStatColor(store.activePet.cleanliness)
              }"
            ></div>
          </div>
          <span class="stat-value">{{ Math.round(store.activePet.cleanliness) }}</span>
        </div>

        <div class="stat-item">
          <span class="stat-label">😊 快乐</span>
          <div class="stat-bar">
            <div
              class="stat-fill"
              :style="{
                width: store.activePet.happiness + '%',
                background: getStatColor(store.activePet.happiness)
              }"
            ></div>
          </div>
          <span class="stat-value">{{ Math.round(store.activePet.happiness) }}</span>
        </div>

        <div class="stat-item">
          <span class="stat-label">⚡ 精力</span>
          <div class="stat-bar">
            <div
              class="stat-fill"
              :style="{
                width: store.activePet.energy + '%',
                background: getStatColor(store.activePet.energy)
              }"
            ></div>
          </div>
          <span class="stat-value">{{ Math.round(store.activePet.energy) }}</span>
        </div>

        <div class="stat-item">
          <span class="stat-label">❤️ 健康</span>
          <div class="stat-bar">
            <div
              class="stat-fill"
              :style="{
                width: store.activePet.health + '%',
                background: getStatColor(store.activePet.health)
              }"
            ></div>
          </div>
          <span class="stat-value">{{ Math.round(store.activePet.health) }}</span>
        </div>
      </div>

      <div class="action-buttons">
        <button class="action-btn" @click="showFeedModal = true">
          <span class="btn-icon">🍖</span>
          <span>喂食</span>
        </button>
        <button class="action-btn" @click="showCleanModal = true">
          <span class="btn-icon">🛁</span>
          <span>清洁</span>
        </button>
        <button class="action-btn" @click="showPlayModal = true">
          <span class="btn-icon">🎾</span>
          <span>玩耍</span>
        </button>
        <button
          class="action-btn"
          @click="toggleSleep"
          :class="{ active: store.activePet.is_sleeping }"
        >
          <span class="btn-icon">{{ store.activePet.is_sleeping ? '☀️' : '😴' }}</span>
          <span>{{ store.activePet.is_sleeping ? '叫醒' : '睡觉' }}</span>
        </button>
        <button class="action-btn" @click="showShopModal = true">
          <span class="btn-icon">🛒</span>
          <span>商店</span>
        </button>
        <button class="action-btn" @click="showDiaryModal = true">
          <span class="btn-icon">📔</span>
          <span>日记</span>
        </button>
        <button class="action-btn" @click="showDecorModal = true">
          <span class="btn-icon">🏠</span>
          <span>装饰</span>
        </button>
        <button class="action-btn" @click="showInventoryModal = true">
          <span class="btn-icon">🎒</span>
          <span>背包</span>
        </button>
        <button
          class="action-btn"
          @click="showInteractModal = true"
          :disabled="store.pets.length < 2 || store.activePet?.stage === 'egg'"
        >
          <span class="btn-icon">🤝</span>
          <span>互动</span>
        </button>
        <button class="action-btn" @click="openTaskModal">
          <span class="btn-icon">📋</span>
          <span>任务</span>
        </button>
        <button class="action-btn" @click="openExploreModal">
          <span class="btn-icon">🗺️</span>
          <span>探险</span>
        </button>
        <button class="action-btn" @click="openStorageModal">
          <span class="btn-icon">📦</span>
          <span>寄存</span>
        </button>
      </div>
    </div>

    <div v-if="showFeedModal" class="modal-overlay" @click.self="showFeedModal = false">
      <div class="modal-content">
        <h2>🍖 喂食</h2>
        <div class="feed-options">
          <button class="feed-item btn" @click="feed('food_normal')">
            <span class="item-icon">🥗</span>
            <span>普通食物</span>
            <span class="item-effect">饥饿+20</span>
          </button>
          <button class="feed-item btn" @click="feed('food_canned')">
            <span class="item-icon">🥫</span>
            <span>高级罐头</span>
            <span class="item-effect">饥饿+40 快乐+10</span>
          </button>
          <button class="feed-item btn" @click="feed('medicine')">
            <span class="item-icon">💊</span>
            <span>万能药</span>
            <span class="item-effect">健康+30</span>
          </button>
        </div>
        <button class="btn" @click="showFeedModal = false">关闭</button>
      </div>
    </div>

    <div v-if="showCleanModal" class="modal-overlay" @click.self="showCleanModal = false">
      <div class="modal-content">
        <h2>🛁 清洁</h2>
        <div class="clean-options">
          <button class="clean-item btn" @click="clean('bath')">
            <span class="item-icon">🚿</span>
            <span>洗澡</span>
            <span class="item-effect">清洁+30 快乐+10</span>
          </button>
          <button class="clean-item btn" @click="clean('groom')">
            <span class="item-icon">🪮</span>
            <span>梳毛</span>
            <span class="item-effect">清洁+15 快乐+15</span>
          </button>
        </div>
        <button class="btn" @click="showCleanModal = false">关闭</button>
      </div>
    </div>

    <div v-if="showPlayModal" class="modal-overlay" @click.self="showPlayModal = false">
      <div class="modal-content">
        <h2>🎾 玩耍</h2>
        <div class="play-options">
          <button class="play-item btn" @click="play('ball')">
            <span class="item-icon">⚽</span>
            <span>抛球</span>
            <span class="item-effect">快乐+20 精力-15</span>
          </button>
          <button class="play-item btn" @click="play('teaser')">
            <span class="item-icon">🪶</span>
            <span>逗猫棒</span>
            <span class="item-effect">快乐+25 精力-10</span>
          </button>
          <button class="play-item btn" @click="play('tickle')">
            <span class="item-icon">🤏</span>
            <span>挠痒痒</span>
            <span class="item-effect">快乐+30 精力-5</span>
          </button>
        </div>
        <button class="btn" @click="showPlayModal = false">关闭</button>
      </div>
    </div>

    <div v-if="showShopModal" class="modal-overlay" @click.self="showShopModal = false">
      <div class="modal-content">
        <h2>🛒 道具商店</h2>
        <p class="shop-coins">💰 金币: {{ store.player.coins }}</p>
        <div class="shop-items">
          <div
            v-for="(item, key) in store.shopItems"
            :key="key"
            class="shop-item card"
          >
            <div class="shop-item-info">
              <span class="shop-item-name">{{ item.name }}</span>
              <span class="shop-item-price">💰 {{ item.price }}</span>
            </div>
            <div class="shop-item-effect">
              <span v-for="(val, stat) in item.effect" :key="stat">
                {{ getStatName(stat) }} {{ val > 0 ? '+' : '' }}{{ val }}
              </span>
            </div>
            <button
              class="btn btn-primary"
              @click="buyItem(key)"
              :disabled="store.player.coins < item.price"
            >
              购买
            </button>
          </div>
        </div>
        <button class="btn" @click="showShopModal = false">关闭</button>
      </div>
    </div>

    <div v-if="showInventoryModal" class="modal-overlay" @click.self="showInventoryModal = false">
      <div class="modal-content">
        <h2>🎒 我的背包</h2>
        <div v-if="Object.keys(store.inventory).length === 0" class="empty-inv">
          背包空空如也...
        </div>
        <div v-else class="inventory-items">
          <div
            v-for="(qty, key) in store.inventory"
            :key="key"
            class="inv-item card"
          >
            <span class="inv-item-name">{{ store.shopItems[key]?.name || key }}</span>
            <span class="inv-item-qty">x{{ qty }}</span>
            <button
              class="btn btn-success"
              @click="useItem(key)"
              :disabled="qty <= 0"
            >
              使用
            </button>
          </div>
        </div>
        <button class="btn" @click="showInventoryModal = false">关闭</button>
      </div>
    </div>

    <div v-if="showDiaryModal" class="modal-overlay" @click.self="showDiaryModal = false">
      <div class="modal-content">
        <h2>📔 宠物日记</h2>
        <div v-if="store.diary.length === 0" class="empty-diary">
          还没有日记记录...
        </div>
        <div v-else class="diary-list">
          <div
            v-for="entry in store.diary"
            :key="entry.id"
            class="diary-entry"
          >
            <span class="diary-time">{{ entry.created_at }}</span>
            <span class="diary-pet" v-if="entry.pet_name">[{{ entry.pet_name }}]</span>
            <span class="diary-msg">{{ entry.message }}</span>
          </div>
        </div>
        <button class="btn" @click="showDiaryModal = false">关闭</button>
      </div>
    </div>

    <div v-if="showDecorModal" class="modal-overlay" @click.self="showDecorModal = false">
      <div class="modal-content">
        <h2>🏠 房间装饰</h2>
        <h3>选择背景</h3>
        <div class="bg-list">
          <div
            v-for="bg in store.backgrounds"
            :key="bg.id"
            class="bg-item card"
            :class="{ active: store.room?.background === bg.id }"
            @click="changeBg(bg)"
          >
            <div class="bg-preview" :style="{ background: bg.color }"></div>
            <span class="bg-name">{{ bg.name }}</span>
            <span v-if="!isBgOwned(bg.id)" class="bg-owned">已拥有</span>
            <span v-else class="bg-price">💰 {{ bg.price }}</span>
          </div>
        </div>
        <button class="btn" @click="showDecorModal = false">关闭</button>
      </div>
    </div>

    <div v-if="showGameModal" class="modal-overlay" @click.self="closeGame">
      <div class="modal-content game-modal">
        <template v-if="!currentGame">
          <h2>🎮 小游戏乐园</h2>
          <p class="game-desc">和你的宠物一起玩游戏吧！赢了有金币奖励哦~</p>
          <div class="game-list">
            <div class="game-item card" @click="selectGame('gomoku')">
              <span class="game-icon">⚫</span>
              <span class="game-name">五子棋</span>
              <span class="game-desc">五子连珠获胜</span>
            </div>
            <div class="game-item card" @click="selectGame('tictactoe')">
              <span class="game-icon">⭕</span>
              <span class="game-name">井字棋</span>
              <span class="game-desc">经典三子棋</span>
            </div>
            <div class="game-item card" @click="selectGame('match')">
              <span class="game-icon">🃏</span>
              <span class="game-name">记忆翻牌</span>
              <span class="game-desc">翻牌配对游戏</span>
            </div>
          </div>
        </template>

        <template v-else-if="currentGame === 'gomoku'">
          <GomokuGame @close="closeGame" @win="handleGameWin" />
        </template>

        <template v-else-if="currentGame === 'tictactoe'">
          <TicTacToeGame @close="closeGame" @win="handleGameWin" />
        </template>

        <template v-else-if="currentGame === 'match'">
          <MatchGame @close="closeGame" @win="handleGameWin" />
        </template>

        <button v-if="!currentGame" class="btn" @click="closeGame">关闭</button>
      </div>
    </div>

    <div v-if="showInteractModal" class="modal-overlay" @click.self="showInteractModal = false">
      <div class="modal-content interact-modal">
        <h2>🤝 宠物互动</h2>
        <p class="interact-desc">让你的宠物和小伙伴一起玩吧！</p>
        
        <div v-if="!isInteracting && !interactResult">
          <div class="interact-targets">
            <h4>选择互动对象：</h4>
            <div class="target-list">
              <div
                v-for="pet in otherPets"
                :key="pet.id"
                class="target-item card"
                :class="{ selected: selectedTarget === pet.id }"
                @click="selectedTarget = pet.id"
              >
                <span class="target-emoji">{{ pet.emoji }}</span>
                <span class="target-name">{{ pet.name }}</span>
                <span class="target-stage">{{ pet.stage_name }}</span>
              </div>
            </div>
          </div>

          <div class="interact-types">
            <h4>选择互动方式：</h4>
            <div class="type-list">
              <div
                v-for="type in interactionTypes"
                :key="type.id"
                class="type-item card"
                :class="{ selected: selectedType === type.id }"
                @click="selectedType = type.id"
              >
                <span class="type-name">{{ type.name }}</span>
              </div>
            </div>
          </div>

          <div class="interact-actions">
            <button
              class="btn btn-primary"
              @click="startInteract"
              :disabled="!selectedTarget || !selectedType"
            >
              ✨ 开始互动
            </button>
            <button class="btn" @click="showInteractModal = false">取消</button>
          </div>
        </div>

        <div v-if="isInteracting" class="interacting-view">
          <div class="interact-animation">
            <span class="anim-pet anim-pet1" :class="{ 'animate-bounce': true }">
              {{ store.activePet?.emoji }}
            </span>
            <span class="anim-hearts">
              <span class="heart" style="animation-delay: 0s">❤️</span>
              <span class="heart" style="animation-delay: 0.3s">💕</span>
              <span class="heart" style="animation-delay: 0.6s">💖</span>
            </span>
            <span class="anim-pet anim-pet2" :class="{ 'animate-bounce-reverse': true }">
              {{ targetPet?.emoji }}
            </span>
          </div>
          <p class="interact-status">{{ interactStatus }}</p>
        </div>

        <div v-if="interactResult" class="interact-result">
          <div class="result-header">
            <span class="result-emoji">{{ interactResult.isError ? '😢' : '🎉' }}</span>
            <h3>{{ interactResult.isError ? '互动出了点小问题' : '互动完成！' }}</h3>
          </div>
          <div v-if="!interactResult.isError" class="result-pets">
            <span class="result-pet">{{ store.activePet?.emoji }} {{ store.activePet?.name }}</span>
            <span class="result-arrow">+</span>
            <span class="result-pet">{{ targetPet?.emoji }} {{ targetPet?.name }}</span>
          </div>
          <p class="result-message" :class="{ 'error-message': interactResult.isError }">
            {{ interactResult.message }}
          </p>
          <div v-if="!interactResult.isError" class="result-rewards">
            <span class="reward-item">💰 {{ interactResult.coin_reward }} 金币</span>
            <span class="reward-item">😊 心情 +{{ interactResult.happiness_bonus }}</span>
          </div>
          <button class="btn btn-primary" @click="closeInteractModal">
            {{ interactResult.isError ? '知道了' : '太棒了！' }}
          </button>
        </div>
      </div>
    </div>

    <div v-if="showTaskModal" class="modal-overlay" @click.self="closeTaskModal">
      <div class="modal-content task-modal">
        <h2>📋 每日任务</h2>
        <p class="task-desc">完成任务获取丰厚奖励！</p>
        <div v-if="store.tasks.length === 0" class="empty-tasks">
          暂无任务...
        </div>
        <div v-else class="task-list">
          <div
            v-for="task in store.tasks"
            :key="task.id"
            class="task-item card"
            :class="{ completed: task.status === 'completed', claimed: task.status === 'claimed' }"
          >
            <div class="task-info">
              <span class="task-name">{{ task.name }}</span>
              <span class="task-desc-text">{{ task.desc }}</span>
              <div class="task-progress">
                <div class="progress-bar">
                  <div
                    class="progress-fill"
                    :style="{ width: Math.min(100, (task.progress / task.target) * 100) + '%' }"
                  ></div>
                </div>
                <span class="progress-text">{{ task.progress }}/{{ task.target }}</span>
              </div>
              <div class="task-reward">
                <span>奖励: 💰{{ task.reward_coins }}</span>
                <span v-if="task.reward_item"> + 🎁物品</span>
              </div>
            </div>
            <button
              v-if="task.status === 'completed'"
              class="btn btn-success"
              @click="claimTask(task.id)"
            >
              领取奖励
            </button>
            <span v-else-if="task.status === 'claimed'" class="claimed-tag">已领取</span>
            <span v-else class="progress-tag">进行中</span>
          </div>
        </div>
        <button class="btn" @click="closeTaskModal">关闭</button>
      </div>
    </div>

    <div v-if="showExploreModal" class="modal-overlay" @click.self="showExploreModal = false">
      <div class="modal-content explore-modal">
        <h2>🗺️ 宠物探险</h2>
        <p class="explore-desc">让宠物去探险，带回金币和宝物！</p>

        <div v-if="!showStartExplore" class="explore-records">
          <h3>探险记录</h3>
          <div v-if="store.explorations.length === 0" class="empty-explore">
            还没有探险记录...
          </div>
          <div v-else class="explore-list">
            <div
              v-for="exp in store.explorations"
              :key="exp.id"
              class="explore-item card"
            >
              <div class="explore-header">
                <span class="explore-place">{{ exp.place_emoji }} {{ exp.place_name }}</span>
                <span class="explore-status">
                  <span v-if="exp.status === 'completed'" class="status-completed">已完成</span>
                  <span v-else-if="exp.can_claim" class="status-can-claim">可领取</span>
                  <span v-else class="status-ongoing">探险中...</span>
                </span>
              </div>
              <div class="explore-pets">
                <span v-for="p in exp.pets" :key="p.id" class="explore-pet">
                  {{ p.emoji }} {{ p.name }}
                </span>
              </div>
              <div v-if="exp.status === 'completed'" class="explore-rewards">
                <span>💰 {{ exp.reward_coins }} 金币</span>
                <span v-if="exp.reward_items?.length">
                  🎁 {{ exp.reward_items.length }} 个物品
                </span>
              </div>
              <button
                v-if="exp.can_claim"
                class="btn btn-success"
                @click="claimExp(exp.id)"
              >
                领取奖励
              </button>
            </div>
          </div>
          <button class="btn btn-primary" @click="showStartExplore = true">
            ✨ 开始新探险
          </button>
        </div>

        <div v-else class="start-explore">
          <h3>选择探险地点</h3>
          <div class="place-list">
            <div
              v-for="place in store.explorationPlaces"
              :key="place.id"
              class="place-item card"
              :class="{ selected: selectedPlace === place.id }"
              @click="selectedPlace = place.id"
            >
              <span class="place-emoji">{{ place.emoji }}</span>
              <span class="place-name">{{ place.name }}</span>
              <span class="place-time">⏱️ {{ place.duration }}秒</span>
            </div>
          </div>

          <h3 style="margin-top: 20px">选择宠物(1-3只)</h3>
          <div class="pet-select-list">
            <div
              v-for="pet in availablePetsForExplore"
              :key="pet.id"
              class="pet-select-item card"
              :class="{ selected: selectedPetIds.includes(pet.id), disabled: pet.energy < 30 }"
              @click="togglePetSelection(pet.id, pet.energy)"
            >
              <span class="pet-select-emoji">{{ pet.emoji }}</span>
              <span class="pet-select-name">{{ pet.name }}</span>
              <span class="pet-select-energy">⚡{{ Math.round(pet.energy) }}</span>
            </div>
          </div>

          <div class="explore-actions">
            <button
              class="btn btn-primary"
              @click="startExplore"
              :disabled="!selectedPlace || selectedPetIds.length === 0"
            >
              🚀 出发探险
            </button>
            <button class="btn" @click="showStartExplore = false">返回</button>
          </div>
        </div>

        <button v-if="!showStartExplore" class="btn" @click="showExploreModal = false">关闭</button>
      </div>
    </div>

    <div v-if="showStorageModal" class="modal-overlay" @click.self="showStorageModal = false">
      <div class="modal-content storage-modal">
        <h2>📦 宠物寄存</h2>
        <p class="storage-desc">寄存宠物可以为新宠物腾出位置，随时可以取回！</p>

        <div class="storage-tabs">
          <button
            class="tab-btn"
            :class="{ active: storageTab === 'active' }"
            @click="storageTab = 'active'"
          >
            身边的宠物 ({{ store.pets.length }})
          </button>
          <button
            class="tab-btn"
            :class="{ active: storageTab === 'stored' }"
            @click="storageTab = 'stored'"
          >
            寄存的宠物 ({{ store.storedPets.length }})
          </button>
        </div>

        <div v-if="storageTab === 'active'" class="storage-pet-list">
          <div v-if="store.pets.length === 0" class="empty-storage">
            身边还没有宠物...
          </div>
          <div
            v-for="pet in store.pets"
            :key="pet.id"
            class="storage-pet-item card"
          >
            <span class="storage-pet-emoji">{{ pet.emoji }}</span>
            <div class="storage-pet-info">
              <span class="storage-pet-name">{{ pet.name }}</span>
              <span class="storage-pet-stage">{{ pet.stage_name }}</span>
            </div>
            <button
              class="btn btn-warning"
              @click="confirmStore(pet)"
              :disabled="pet.is_exploring"
            >
              寄存
            </button>
            <button
              class="btn btn-danger"
              @click="confirmGiveAway(pet)"
            >
              送人
            </button>
          </div>
        </div>

        <div v-else class="storage-pet-list">
          <div v-if="store.storedPets.length === 0" class="empty-storage">
            还没有寄存的宠物...
          </div>
          <div
            v-for="pet in store.storedPets"
            :key="pet.id"
            class="storage-pet-item card"
          >
            <span class="storage-pet-emoji">{{ pet.emoji }}</span>
            <div class="storage-pet-info">
              <span class="storage-pet-name">{{ pet.name }}</span>
              <span class="storage-pet-stage">{{ pet.stage_name }}</span>
            </div>
            <button
              class="btn btn-success"
              @click="takeBackPet(pet.id)"
              :disabled="store.pets.length >= 3"
            >
              取回
            </button>
          </div>
        </div>

        <button class="btn" @click="showStorageModal = false">关闭</button>
      </div>
    </div>

    <div v-if="showStoreConfirmModal" class="modal-overlay" @click.self="showStoreConfirmModal = false">
      <div class="modal-content delete-modal">
        <h3>📦 确认寄存宠物？</h3>
        <p>你确定要将 <strong>{{ petToStore?.name }}</strong> 寄存吗？</p>
        <p class="warning">寄存后可以随时取回宠物！</p>
        <div class="delete-actions">
          <button class="btn btn-warning" @click="doStore">确认寄存</button>
          <button class="btn" @click="showStoreConfirmModal = false">取消</button>
        </div>
      </div>
    </div>

    <div v-if="showGiveAwayModal" class="modal-overlay" @click.self="showGiveAwayModal = false">
      <div class="modal-content delete-modal">
        <h3>🎁 确认赠送宠物？</h3>
        <p>你确定要将 <strong>{{ petToGiveAway?.name }}</strong> 送给别人吗？</p>
        <p class="warning">赠送后可获得 30 金币感谢金，但宠物将永远离开！</p>
        <div class="delete-actions">
          <button class="btn btn-danger" @click="doGiveAway">确认赠送</button>
          <button class="btn" @click="showGiveAwayModal = false">取消</button>
        </div>
      </div>
    </div>

    <div v-if="showDeleteModal" class="modal-overlay" @click.self="showDeleteModal = false">
      <div class="modal-content delete-modal">
        <h3>⚠️ 确认放生宠物？</h3>
        <p>你确定要将 <strong>{{ petToDelete?.name }}</strong> 放生吗？</p>
        <p class="warning">放生后宠物将永远离开，无法找回！</p>
        <div class="delete-actions">
          <button class="btn btn-danger" @click="deletePet">💔 确认放生</button>
          <button class="btn" @click="showDeleteModal = false">取消</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { usePetStore } from '../stores/petStore'
import GomokuGame from '../components/GomokuGame.vue'
import TicTacToeGame from '../components/TicTacToeGame.vue'
import MatchGame from '../components/MatchGame.vue'

const store = usePetStore()

const showFeedModal = ref(false)
const showCleanModal = ref(false)
const showPlayModal = ref(false)
const showShopModal = ref(false)
const showInventoryModal = ref(false)
const showDiaryModal = ref(false)
const showDecorModal = ref(false)
const showGameModal = ref(false)
const currentGame = ref(null)
const showDeleteModal = ref(false)
const petToDelete = ref(null)
const showInteractModal = ref(false)
const selectedTarget = ref(null)
const selectedType = ref('play')
const interactionTypes = ref([
  { id: 'play', name: '一起玩耍 🎮' },
  { id: 'share', name: '分享零食 🍪' },
  { id: 'hug', name: '互相抱抱 🤗' },
  { id: 'chat', name: '聊天谈心 💬' }
])
const isPlaying = ref(false)
const isInteracting = ref(false)
const interactStatus = ref('')
const interactResult = ref(null)

const targetPet = computed(() => {
  if (!selectedTarget.value) return null
  return store.pets.find(p => p.id === selectedTarget.value)
})

const showTaskModal = ref(false)
const showExploreModal = ref(false)
const showStorageModal = ref(false)
const showStoreConfirmModal = ref(false)
const showGiveAwayModal = ref(false)
const petToStore = ref(null)
const petToGiveAway = ref(null)
const storageTab = ref('active')

const showStartExplore = ref(false)
const selectedPlace = ref(null)
const selectedPetIds = ref([])

let refreshInterval = null
let taskRefreshInterval = null

onMounted(() => {
  refreshInterval = setInterval(() => {
    if (store.activePet) {
      store.fetchActivePet()
    }
  }, 10000)
})

onUnmounted(() => {
  if (refreshInterval) {
    clearInterval(refreshInterval)
  }
  if (taskRefreshInterval) {
    clearInterval(taskRefreshInterval)
  }
})

const isHappy = computed(() => {
  if (!store.activePet) return false
  return store.activePet.happiness > 70 && !store.activePet.is_sleeping
})

const roomStyle = computed(() => {
  if (!store.room) return {}
  const bg = store.backgrounds.find(b => b.id === store.room.background)
  if (bg) {
    return { background: `linear-gradient(180deg, ${bg.color}88, ${bg.color}44)` }
  }
  return {}
})

const otherPets = computed(() => {
  if (!store.activePet) return []
  return store.pets.filter(p => p.id !== store.activePet.id && p.stage !== 'egg')
})

const getStatColor = (value) => {
  if (value >= 70) return '#66bb6a'
  if (value >= 40) return '#ffa726'
  return '#ef5350'
}

const getStatName = (stat) => {
  const names = {
    hunger: '饥饿',
    cleanliness: '清洁',
    happiness: '快乐',
    energy: '精力',
    health: '健康'
  }
  return names[stat] || stat
}

const switchPet = (petId) => {
  store.activatePet(petId)
}

const petClick = () => {
  if (!store.activePet) return
  store.petThePet(store.activePet.id)
}

const feed = (itemId) => {
  if (!store.activePet) return
  store.feedPet(store.activePet.id, itemId)
  showFeedModal.value = false
  refreshTasksIfOpen()
}

const clean = (action) => {
  if (!store.activePet) return
  store.cleanPet(store.activePet.id, action)
  showCleanModal.value = false
  refreshTasksIfOpen()
}

const play = (game) => {
  if (!store.activePet) return
  isPlaying.value = true
  store.playWithPet(store.activePet.id, game)
  setTimeout(() => {
    isPlaying.value = false
  }, 1000)
  showPlayModal.value = false
  refreshTasksIfOpen()
}

const toggleSleep = () => {
  if (!store.activePet) return
  if (store.activePet.is_sleeping) {
    store.wakePet(store.activePet.id)
  } else {
    store.sleepPet(store.activePet.id)
  }
}

const buyItem = (itemId) => {
  store.buyItem(itemId)
}

const useItem = (itemId) => {
  if (!store.activePet) return
  store.useItem(itemId, store.activePet.id)
  refreshTasksIfOpen()
}

const doCheckin = async () => {
  const success = await store.dailyCheckin()
  if (success) {
    refreshTasksIfOpen()
  }
}

const isBgOwned = (bgId) => {
  if (!store.room) return false
  return store.room.owned_backgrounds?.includes(bgId)
}

const changeBg = (bg) => {
  store.changeBackground(bg.id)
}

const advanceDay = () => {
  store.advanceDay()
}

const selectGame = (game) => {
  currentGame.value = game
}

const closeGame = () => {
  currentGame.value = null
  showGameModal.value = false
}

const handleGameWin = (reward = 20) => {
  store.player.coins += reward
  store.showMessage(`恭喜获胜！获得 ${reward} 金币！`)
  if (store.activePet) {
    store.activePet.happiness = Math.min(100, store.activePet.happiness + 10)
  }
  store.fetchTasks()
}

const confirmDelete = (pet) => {
  petToDelete.value = pet
  showDeleteModal.value = true
}

const deletePet = async () => {
  if (!petToDelete.value) return
  const success = await store.deletePet(petToDelete.value.id)
  if (success) {
    showDeleteModal.value = false
    petToDelete.value = null
  }
}

const interactMessages = {
  play: ['它们在追逐打闹！', '玩得不亦乐乎！', '真是两个开心果！', '一起玩球球~'],
  share: ['分享零食真开心！', '好东西要一起分享！', '真是大方的宝宝！'],
  hug: ['紧紧抱在一起！', '好温暖的抱抱~', '感情真好！'],
  chat: ['叽叽喳喳聊个不停！', '好像在说悄悄话~', '交流感情中...']
}

const startInteract = async () => {
  if (!store.activePet || !selectedTarget.value || !selectedType.value) return
  
  isInteracting.value = true
  interactResult.value = null
  
  const messages = interactMessages[selectedType.value] || ['互动中...']
  
  for (let i = 0; i < messages.length; i++) {
    if (!isInteracting.value) return
    interactStatus.value = messages[i]
    await new Promise(resolve => setTimeout(resolve, 600))
  }
  
  const typeInfo = interactionTypes.value.find(t => t.id === selectedType.value)
  interactStatus.value = `${typeInfo?.name || '互动'} 完成！`
  
  await new Promise(resolve => setTimeout(resolve, 500))
  
  try {
    const res = await store.interactPetsRaw(store.activePet.id, selectedTarget.value, selectedType.value)
    if (res?.success) {
      interactResult.value = {
        message: res.message,
        coin_reward: res.coin_reward,
        happiness_bonus: 10
      }
      store.player.coins = res.coins
      await store.fetchPets()
      await store.fetchDiary()
    } else {
      interactResult.value = {
        message: res?.error || '互动失败',
        coin_reward: 0,
        happiness_bonus: 0,
        isError: true
      }
    }
  } catch (e) {
    interactResult.value = {
      message: e.response?.data?.error || '互动失败',
      coin_reward: 0,
      happiness_bonus: 0,
      isError: true
    }
  } finally {
    isInteracting.value = false
  }
}

const closeInteractModal = () => {
  showInteractModal.value = false
  selectedTarget.value = null
  selectedType.value = 'play'
  interactResult.value = null
  isInteracting.value = false
}

const openTaskModal = async () => {
  showTaskModal.value = true
  await store.fetchTasks()
  if (taskRefreshInterval) {
    clearInterval(taskRefreshInterval)
  }
  taskRefreshInterval = setInterval(() => {
    if (showTaskModal.value) {
      store.fetchTasks()
    } else {
      clearInterval(taskRefreshInterval)
      taskRefreshInterval = null
    }
  }, 3000)
}

const closeTaskModal = () => {
  showTaskModal.value = false
  if (taskRefreshInterval) {
    clearInterval(taskRefreshInterval)
    taskRefreshInterval = null
  }
}

const refreshTasksIfOpen = () => {
  if (showTaskModal.value) {
    store.fetchTasks()
  }
}

const openExploreModal = async () => {
  showExploreModal.value = true
  showStartExplore.value = false
  selectedPlace.value = null
  selectedPetIds.value = []
  await store.fetchExplorations()
  await store.fetchExplorationPlaces()
}

const openStorageModal = async () => {
  showStorageModal.value = true
  storageTab.value = 'active'
  await store.fetchStoredPets()
}

const claimTask = async (taskId) => {
  await store.claimTask(taskId)
}

const availablePetsForExplore = computed(() => {
  return store.pets.filter(p => p.stage !== 'egg' && !p.is_exploring)
})

const togglePetSelection = (petId, energy) => {
  if (energy < 30) return
  const idx = selectedPetIds.value.indexOf(petId)
  if (idx >= 0) {
    selectedPetIds.value.splice(idx, 1)
  } else if (selectedPetIds.value.length < 3) {
    selectedPetIds.value.push(petId)
  }
}

const startExplore = async () => {
  if (!selectedPlace.value || selectedPetIds.value.length === 0) return
  const success = await store.startExploration(selectedPetIds.value, selectedPlace.value)
  if (success) {
    showStartExplore.value = false
    selectedPlace.value = null
    selectedPetIds.value = []
  }
}

const claimExp = async (expId) => {
  await store.claimExploration(expId)
}

const confirmStore = (pet) => {
  petToStore.value = pet
  showStoreConfirmModal.value = true
}

const doStore = async () => {
  if (!petToStore.value) return
  const success = await store.storePet(petToStore.value.id)
  if (success) {
    showStoreConfirmModal.value = false
    petToStore.value = null
  }
}

const takeBackPet = async (petId) => {
  await store.takeBackPet(petId)
}

const confirmGiveAway = (pet) => {
  petToGiveAway.value = pet
  showGiveAwayModal.value = true
}

const doGiveAway = async () => {
  if (!petToGiveAway.value) return
  const success = await store.giveAwayPet(petToGiveAway.value.id)
  if (success) {
    showGiveAwayModal.value = false
    petToGiveAway.value = null
  }
}
</script>

<style scoped>
.home-page {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.top-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.coins-display {
  background: var(--card-bg);
  padding: 10px 20px;
  border-radius: 15px;
  border: 3px solid var(--text-color);
  font-weight: bold;
  font-size: 1.2em;
  box-shadow: 3px 3px 0 var(--text-color);
}

.coin-icon {
  margin-right: 8px;
}

.no-pet {
  text-align: center;
  padding: 60px 20px;
  max-width: 500px;
  margin: 100px auto;
}

.no-pet h2 {
  color: var(--text-color);
  margin-bottom: 15px;
}

.no-pet p {
  color: #8d6e63;
  margin-bottom: 25px;
}

.pet-switcher {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
  overflow-x: auto;
  padding-bottom: 5px;
}

.pet-tab {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: var(--card-bg);
  border: 3px solid var(--text-color);
  border-radius: 15px;
  cursor: pointer;
  white-space: nowrap;
  box-shadow: 3px 3px 0 var(--text-color);
  transition: all 0.1s;
}

.pet-tab.active {
  background: var(--primary-color);
  color: white;
}

.pet-tab:hover {
  transform: translate(1px, 1px);
  box-shadow: 2px 2px 0 var(--text-color);
}

.tab-emoji {
  font-size: 1.5em;
}

.add-pet-btn {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  border: 3px solid var(--text-color);
  background: var(--success-color);
  color: white;
  font-size: 1.5em;
  font-weight: bold;
  cursor: pointer;
  box-shadow: 3px 3px 0 var(--text-color);
}

.room {
  min-height: 300px;
  border: 4px solid var(--text-color);
  border-radius: 25px;
  margin-bottom: 20px;
  position: relative;
  overflow: hidden;
  box-shadow: 6px 6px 0 var(--text-color);
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(180deg, #87ceeb88, #98fb9888);
}

.effect {
  position: absolute;
  font-size: 1.5em;
  opacity: 0.7;
}

.pet-display {
  text-align: center;
  position: relative;
}

.mood-bubble {
  position: absolute;
  top: -40px;
  left: 50%;
  transform: translateX(-50%);
  background: white;
  padding: 8px 12px;
  border-radius: 20px;
  border: 2px solid var(--text-color);
  font-size: 1.5em;
  box-shadow: 2px 2px 0 var(--text-color);
}

.pet-emoji {
  font-size: 6em;
  margin-bottom: 10px;
  transition: transform 0.2s;
}

.pet-emoji.sick {
  filter: grayscale(30%);
}

.pet-info h2 {
  color: var(--text-color);
  margin-bottom: 5px;
}

.pet-info .stage {
  color: #8d6e63;
  font-size: 0.9em;
}

.pet-info .age {
  color: #a1887f;
  font-size: 0.85em;
}

.stats-panel {
  margin-bottom: 20px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.stat-label {
  width: 80px;
  font-weight: bold;
  color: var(--text-color);
}

.stat-bar {
  flex: 1;
}

.stat-value {
  width: 40px;
  text-align: right;
  font-weight: bold;
  color: var(--text-color);
}

.action-buttons {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.action-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  padding: 15px 10px;
  border: 3px solid var(--text-color);
  border-radius: 15px;
  background: var(--card-bg);
  cursor: pointer;
  font-family: inherit;
  font-weight: bold;
  color: var(--text-color);
  box-shadow: 3px 3px 0 var(--text-color);
  transition: all 0.1s;
}

.action-btn:hover {
  transform: translate(1px, 1px);
  box-shadow: 2px 2px 0 var(--text-color);
}

.action-btn:active {
  transform: translate(3px, 3px);
  box-shadow: 0 0 0 var(--text-color);
}

.action-btn.active {
  background: var(--warning-color);
  color: white;
}

.btn-icon {
  font-size: 2em;
}

.feed-options,
.clean-options,
.play-options {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin: 20px 0;
}

.feed-item,
.clean-item,
.play-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  text-align: left;
}

.item-icon {
  font-size: 2em;
}

.item-effect {
  margin-left: auto;
  color: #666;
  font-size: 0.9em;
}

.shop-coins {
  text-align: center;
  font-size: 1.2em;
  margin-bottom: 20px;
  color: var(--text-color);
  font-weight: bold;
}

.shop-items {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 15px;
  margin-bottom: 20px;
}

.shop-item {
  text-align: center;
}

.shop-item-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.shop-item-name {
  font-weight: bold;
  color: var(--text-color);
}

.shop-item-price {
  color: var(--warning-color);
  font-weight: bold;
}

.shop-item-effect {
  font-size: 0.85em;
  color: #666;
  margin-bottom: 10px;
}

.shop-item-effect span {
  display: inline-block;
  margin-right: 8px;
}

.empty-inv,
.empty-diary {
  text-align: center;
  padding: 40px;
  color: #999;
}

.inventory-items {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 20px;
}

.inv-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 12px 15px;
}

.inv-item-name {
  flex: 1;
  font-weight: bold;
  color: var(--text-color);
}

.inv-item-qty {
  color: #666;
  margin-right: 10px;
}

.diary-list {
  max-height: 400px;
  overflow-y: auto;
  margin-bottom: 20px;
}

.diary-entry {
  padding: 10px;
  border-bottom: 1px solid #eee;
  font-size: 0.9em;
}

.diary-time {
  color: #999;
  margin-right: 8px;
  font-size: 0.85em;
}

.diary-pet {
  color: var(--primary-color);
  font-weight: bold;
  margin-right: 8px;
}

.diary-msg {
  color: var(--text-color);
}

.bg-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 15px;
  margin: 20px 0;
}

.bg-item {
  text-align: center;
  cursor: pointer;
  padding: 10px;
  transition: all 0.2s;
}

.bg-item.active {
  border-color: var(--primary-color);
}

.bg-preview {
  height: 60px;
  border-radius: 10px;
  margin-bottom: 8px;
  border: 2px solid var(--text-color);
}

.bg-name {
  display: block;
  font-weight: bold;
  color: var(--text-color);
  margin-bottom: 4px;
}

.bg-owned {
  color: var(--success-color);
  font-size: 0.85em;
}

.bg-price {
  color: var(--warning-color);
  font-size: 0.85em;
}

h2 {
  color: var(--text-color);
  margin-bottom: 15px;
  text-align: center;
}

h3 {
  color: var(--text-color);
  margin: 15px 0 10px;
}

.modal-content > button {
  display: block;
  margin: 0 auto;
}

.top-buttons {
  display: flex;
  gap: 10px;
}

.hatch-hint {
  position: absolute;
  bottom: -30px;
  left: 50%;
  transform: translateX(-50%);
  background: white;
  padding: 5px 10px;
  border-radius: 10px;
  border: 2px solid var(--text-color);
  font-size: 0.85em;
  color: var(--text-color);
  white-space: nowrap;
}

.game-modal {
  max-width: 600px !important;
  width: 95% !important;
}

.game-desc {
  text-align: center;
  color: #666;
  margin-bottom: 20px;
}

.game-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 15px;
  margin-bottom: 20px;
}

.game-item {
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
  padding: 20px 15px;
}

.game-item:hover {
  transform: translateY(-3px);
  border-color: var(--primary-color);
}

.game-icon {
  font-size: 2.5em;
  display: block;
  margin-bottom: 10px;
}

.game-name {
  font-weight: bold;
  color: var(--text-color);
  display: block;
  margin-bottom: 5px;
}

.game-item .game-desc {
  font-size: 0.8em;
  color: #999;
  margin-bottom: 0;
}

.pet-tab {
  position: relative;
}

.tab-delete {
  position: absolute;
  top: -5px;
  right: -5px;
  width: 18px;
  height: 18px;
  background: #ef5350;
  color: white;
  border-radius: 50%;
  font-size: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  opacity: 0;
  transition: opacity 0.2s;
  font-weight: bold;
}

.pet-tab:hover .tab-delete {
  opacity: 1;
}

.delete-modal {
  max-width: 400px !important;
  text-align: center;
}

.delete-modal h3 {
  color: #ef5350;
  margin-bottom: 15px;
}

.delete-modal p {
  margin-bottom: 10px;
  color: var(--text-color);
}

.delete-modal .warning {
  color: #ef5350;
  font-weight: bold;
  margin-bottom: 20px;
}

.delete-actions {
  display: flex;
  gap: 15px;
  justify-content: center;
}

.btn-danger {
  background: #ef5350;
  color: white;
}

.btn-danger:hover {
  background: #e53935;
}

.interact-modal {
  max-width: 500px !important;
}

.interact-modal h2 {
  text-align: center;
  color: var(--text-color);
  margin-bottom: 10px;
}

.interact-desc {
  text-align: center;
  color: #666;
  margin-bottom: 20px;
}

.interact-targets,
.interact-types {
  margin-bottom: 20px;
}

.interact-targets h4,
.interact-types h4 {
  color: var(--text-color);
  margin-bottom: 10px;
}

.target-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 10px;
}

.target-item {
  text-align: center;
  cursor: pointer;
  padding: 15px 10px;
  transition: all 0.2s;
}

.target-item:hover {
  transform: translateY(-2px);
}

.target-item.selected {
  border-color: var(--primary-color);
  background: #fff3e0;
}

.target-emoji {
  font-size: 2em;
  display: block;
  margin-bottom: 5px;
}

.target-name {
  font-weight: bold;
  color: var(--text-color);
  display: block;
}

.target-stage {
  font-size: 0.8em;
  color: #999;
}

.type-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 10px;
}

.type-item {
  text-align: center;
  cursor: pointer;
  padding: 12px 8px;
  transition: all 0.2s;
}

.type-item:hover {
  transform: translateY(-2px);
}

.type-item.selected {
  border-color: var(--primary-color);
  background: #fff3e0;
}

.type-name {
  font-weight: bold;
  color: var(--text-color);
}

.interact-actions {
  display: flex;
  gap: 15px;
  justify-content: center;
  margin-top: 20px;
}

@media (max-width: 600px) {
  .top-buttons {
    flex-wrap: wrap;
    justify-content: flex-end;
  }
  
  .top-buttons .btn {
    padding: 8px 12px;
    font-size: 12px;
  }
  
  .action-buttons {
    grid-template-columns: repeat(4, 1fr);
  }
  
  .action-btn {
    padding: 10px 5px;
  }
  
  .btn-icon {
    font-size: 1.5em;
  }
  
  .tab-delete {
    opacity: 1;
  }
}

.task-modal,
.explore-modal,
.storage-modal {
  max-width: 600px !important;
  width: 95% !important;
}

.task-desc,
.explore-desc,
.storage-desc {
  text-align: center;
  color: #666;
  margin-bottom: 20px;
}

.empty-tasks,
.empty-explore,
.empty-storage {
  text-align: center;
  padding: 40px;
  color: #999;
}

.task-list {
  max-height: 400px;
  overflow-y: auto;
  margin-bottom: 20px;
}

.task-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  margin-bottom: 10px;
}

.task-item.completed {
  border-color: var(--success-color);
  background: #e8f5e9;
}

.task-item.claimed {
  opacity: 0.7;
  background: #f5f5f5;
}

.task-info {
  flex: 1;
}

.task-name {
  font-weight: bold;
  color: var(--text-color);
  display: block;
  margin-bottom: 4px;
}

.task-desc-text {
  color: #666;
  font-size: 0.9em;
  display: block;
  margin-bottom: 8px;
}

.task-progress {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 6px;
}

.progress-bar {
  flex: 1;
  height: 10px;
  background: #e0e0e0;
  border-radius: 5px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: var(--primary-color);
  border-radius: 5px;
  transition: width 0.3s;
}

.progress-text {
  font-size: 0.85em;
  color: #666;
  min-width: 50px;
  text-align: right;
}

.task-reward {
  font-size: 0.9em;
  color: var(--warning-color);
  font-weight: bold;
}

.claimed-tag {
  color: #999;
  font-weight: bold;
}

.progress-tag {
  color: var(--warning-color);
  font-weight: bold;
}

.explore-records {
  margin-bottom: 20px;
}

.explore-list {
  max-height: 300px;
  overflow-y: auto;
  margin-bottom: 20px;
}

.explore-item {
  padding: 15px;
  margin-bottom: 10px;
}

.explore-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.explore-place {
  font-weight: bold;
  color: var(--text-color);
  font-size: 1.1em;
}

.explore-status {
  font-size: 0.9em;
}

.status-completed {
  color: var(--success-color);
  font-weight: bold;
}

.status-can-claim {
  color: var(--warning-color);
  font-weight: bold;
  animation: pulse 1s infinite;
}

.status-ongoing {
  color: var(--primary-color);
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.explore-pets {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}

.explore-pet {
  background: #f0f0f0;
  padding: 4px 8px;
  border-radius: 10px;
  font-size: 0.9em;
}

.explore-rewards {
  display: flex;
  gap: 15px;
  margin-bottom: 10px;
  color: var(--warning-color);
  font-weight: bold;
}

.place-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 10px;
  margin-bottom: 15px;
}

.place-item {
  text-align: center;
  padding: 15px 10px;
  cursor: pointer;
  transition: all 0.2s;
}

.place-item:hover {
  transform: translateY(-2px);
}

.place-item.selected {
  border-color: var(--primary-color);
  background: #e3f2fd;
}

.place-emoji {
  font-size: 2.5em;
  display: block;
  margin-bottom: 5px;
}

.place-name {
  font-weight: bold;
  color: var(--text-color);
  display: block;
  margin-bottom: 3px;
}

.place-time {
  font-size: 0.85em;
  color: #666;
}

.pet-select-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 10px;
  margin-bottom: 20px;
}

.pet-select-item {
  text-align: center;
  padding: 15px 10px;
  cursor: pointer;
  transition: all 0.2s;
}

.pet-select-item:hover:not(.disabled) {
  transform: translateY(-2px);
}

.pet-select-item.selected {
  border-color: var(--primary-color);
  background: #e3f2fd;
}

.pet-select-item.disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.pet-select-emoji {
  font-size: 2em;
  display: block;
  margin-bottom: 5px;
}

.pet-select-name {
  font-weight: bold;
  color: var(--text-color);
  display: block;
  margin-bottom: 3px;
}

.pet-select-energy {
  font-size: 0.85em;
  color: #666;
}

.explore-actions {
  display: flex;
  gap: 15px;
  justify-content: center;
}

.storage-tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
  justify-content: center;
}

.tab-btn {
  padding: 8px 16px;
  border: 2px solid var(--text-color);
  background: var(--card-bg);
  border-radius: 10px;
  cursor: pointer;
  font-family: inherit;
  font-weight: bold;
  color: var(--text-color);
}

.tab-btn.active {
  background: var(--primary-color);
  color: white;
}

.storage-pet-list {
  max-height: 350px;
  overflow-y: auto;
  margin-bottom: 20px;
}

.storage-pet-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 12px 15px;
  margin-bottom: 10px;
}

.storage-pet-emoji {
  font-size: 2em;
}

.storage-pet-info {
  flex: 1;
}

.storage-pet-name {
  font-weight: bold;
  color: var(--text-color);
  display: block;
}

.storage-pet-stage {
  font-size: 0.85em;
  color: #666;
}

.storage-pet-item .btn {
  padding: 6px 12px;
  font-size: 0.9em;
}

.interacting-view {
  text-align: center;
  padding: 40px 20px;
}

.interact-animation {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
  margin-bottom: 30px;
}

.anim-pet {
  font-size: 4em;
  display: inline-block;
}

.animate-bounce {
  animation: bounceLeft 0.6s ease-in-out infinite;
}

.animate-bounce-reverse {
  animation: bounceRight 0.6s ease-in-out infinite;
}

@keyframes bounceLeft {
  0%, 100% { transform: translateY(0) rotate(-5deg); }
  50% { transform: translateY(-20px) rotate(5deg); }
}

@keyframes bounceRight {
  0%, 100% { transform: translateY(0) rotate(5deg); }
  50% { transform: translateY(-20px) rotate(-5deg); }
}

.anim-hearts {
  display: flex;
  flex-direction: column;
  gap: 5px;
  height: 120px;
  justify-content: center;
}

.heart {
  font-size: 1.5em;
  animation: floatUp 1.5s ease-in-out infinite;
  opacity: 0;
}

@keyframes floatUp {
  0% { opacity: 0; transform: translateY(20px) scale(0.5); }
  50% { opacity: 1; transform: translateY(0) scale(1); }
  100% { opacity: 0; transform: translateY(-20px) scale(0.5); }
}

.interact-status {
  font-size: 1.2em;
  color: var(--text-color);
  font-weight: bold;
  animation: fadeIn 0.3s ease-in;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.interact-result {
  text-align: center;
  padding: 20px;
}

.result-header {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-bottom: 20px;
}

.result-emoji {
  font-size: 2em;
}

.result-header h3 {
  margin: 0;
  color: var(--text-color);
  font-size: 1.5em;
}

.result-pets {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 15px;
  margin-bottom: 20px;
  font-size: 1.2em;
}

.result-pet {
  background: #fff3e0;
  padding: 8px 16px;
  border-radius: 20px;
  border: 2px solid var(--primary-color);
}

.result-arrow {
  font-size: 1.5em;
  color: var(--primary-color);
  font-weight: bold;
}

.result-message {
  font-size: 1.1em;
  color: var(--text-color);
  margin-bottom: 20px;
  padding: 15px;
  background: #f5f5f5;
  border-radius: 10px;
}

.result-rewards {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-bottom: 25px;
}

.reward-item {
  background: #fff8e1;
  padding: 10px 20px;
  border-radius: 10px;
  font-weight: bold;
  color: var(--warning-color);
  border: 2px solid #ffc107;
}

.error-message {
  color: #e53935 !important;
  background: #ffebee !important;
  border: 2px solid #e53935;
}
</style>
