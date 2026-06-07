import { defineStore } from 'pinia'
import axios from 'axios'

export const usePetStore = defineStore('pet', {
  state: () => ({
    pets: [],
    activePet: null,
    player: { coins: 0 },
    inventory: {},
    diary: [],
    room: null,
    backgrounds: [],
    petTypes: {},
    shopItems: {},
    tasks: [],
    explorations: [],
    explorationPlaces: [],
    storedPets: [],
    message: null,
    loading: false
  }),

  actions: {
    async fetchAll() {
      this.loading = true
      try {
        await Promise.all([
          this.fetchPets(),
          this.fetchPlayer(),
          this.fetchInventory(),
          this.fetchDiary(),
          this.fetchRoom(),
          this.fetchBackgrounds(),
          this.fetchPetTypes(),
          this.fetchShopItems(),
          this.fetchTasks(),
          this.fetchExplorations(),
          this.fetchExplorationPlaces(),
          this.fetchStoredPets()
        ])
      } catch (e) {
        console.error('Fetch error:', e)
      }
      this.loading = false
    },

    async fetchPets() {
      try {
        const res = await axios.get('/api/pets')
        this.pets = res.data
        this.activePet = this.pets.find(p => p.is_active) || this.pets[0] || null
      } catch (e) {
        console.error(e)
      }
    },

    async fetchActivePet() {
      try {
        const res = await axios.get('/api/pets/active')
        if (res.data) {
          this.activePet = res.data
          const idx = this.pets.findIndex(p => p.id === res.data.id)
          if (idx >= 0) this.pets[idx] = res.data
        }
      } catch (e) {
        console.error(e)
      }
    },

    async fetchPlayer() {
      try {
        const res = await axios.get('/api/player')
        this.player = res.data
      } catch (e) {
        console.error(e)
      }
    },

    async fetchInventory() {
      try {
        const res = await axios.get('/api/inventory')
        this.inventory = res.data
      } catch (e) {
        console.error(e)
      }
    },

    async fetchDiary() {
      try {
        const res = await axios.get('/api/diary')
        this.diary = res.data
      } catch (e) {
        console.error(e)
      }
    },

    async fetchRoom() {
      try {
        const res = await axios.get('/api/room')
        this.room = res.data
      } catch (e) {
        console.error(e)
      }
    },

    async fetchBackgrounds() {
      try {
        const res = await axios.get('/api/backgrounds')
        this.backgrounds = res.data
      } catch (e) {
        console.error(e)
      }
    },

    async fetchPetTypes() {
      try {
        const res = await axios.get('/api/pet-types')
        this.petTypes = res.data
      } catch (e) {
        console.error(e)
      }
    },

    async fetchShopItems() {
      try {
        const res = await axios.get('/api/shop/items')
        this.shopItems = res.data
      } catch (e) {
        console.error(e)
      }
    },

    async createPet(type, name, color) {
      try {
        const res = await axios.post('/api/pets', { type, name, color })
        if (res.data.success) {
          await this.fetchPets()
          this.showMessage('宠物创建成功！')
          return true
        }
      } catch (e) {
        this.showMessage(e.response?.data?.error || '创建失败')
      }
      return false
    },

    async activatePet(petId) {
      try {
        await axios.post(`/api/pets/${petId}/activate`)
        await this.fetchPets()
      } catch (e) {
        console.error(e)
      }
    },

    async feedPet(petId, itemId = 'food_normal') {
      try {
        const res = await axios.post(`/api/pets/${petId}/feed`, { item_id: itemId })
        this.activePet = res.data
        this.showMessage('喂食成功！')
        await this.fetchDiary()
        await this.fetchTasks()
      } catch (e) {
        this.showMessage(e.response?.data?.error || '操作失败')
      }
    },

    async cleanPet(petId, action = 'bath') {
      try {
        const res = await axios.post(`/api/pets/${petId}/clean`, { action })
        this.activePet = res.data
        this.showMessage(action === 'bath' ? '洗澡完成！' : '梳毛完成！')
        await this.fetchDiary()
        await this.fetchTasks()
      } catch (e) {
        this.showMessage(e.response?.data?.error || '操作失败')
      }
    },

    async playWithPet(petId, game = 'ball') {
      try {
        const res = await axios.post(`/api/pets/${petId}/play`, { game })
        this.activePet = res.data
        this.showMessage('玩得很开心！')
        await this.fetchDiary()
        await this.fetchTasks()
      } catch (e) {
        this.showMessage(e.response?.data?.error || '操作失败')
      }
    },

    async sleepPet(petId) {
      try {
        const res = await axios.post(`/api/pets/${petId}/sleep`)
        this.activePet = res.data
        this.showMessage('宠物睡着了... 💤')
        await this.fetchDiary()
      } catch (e) {
        this.showMessage(e.response?.data?.error || '操作失败')
      }
    },

    async wakePet(petId) {
      try {
        const res = await axios.post(`/api/pets/${petId}/wake`)
        this.activePet = res.data
        this.showMessage('宠物醒来了！')
      } catch (e) {
        this.showMessage(e.response?.data?.error || '操作失败')
      }
    },

    async petThePet(petId) {
      try {
        const res = await axios.post(`/api/pets/${petId}/pet`)
        this.activePet = { ...res.data }
        this.showMessage(res.data.message)
      } catch (e) {
        this.showMessage(e.response?.data?.error || '操作失败')
      }
    },

    async buyItem(itemId, quantity = 1) {
      try {
        const res = await axios.post('/api/shop/buy', { item_id: itemId, quantity })
        if (res.data.success) {
          this.player.coins = res.data.coins
          await this.fetchInventory()
          this.showMessage('购买成功！')
          return true
        }
      } catch (e) {
        this.showMessage(e.response?.data?.error || '购买失败')
      }
      return false
    },

    async useItem(itemId, petId) {
      try {
        const res = await axios.post('/api/inventory/use', { item_id: itemId, pet_id: petId })
        this.activePet = res.data
        await this.fetchInventory()
        this.showMessage('使用成功！')
        return true
      } catch (e) {
        this.showMessage(e.response?.data?.error || '使用失败')
      }
      return false
    },

    async changeBackground(bgId) {
      try {
        const res = await axios.post('/api/room/background', { background: bgId })
        if (res.data.success) {
          await this.fetchRoom()
          await this.fetchPlayer()
          this.showMessage('更换背景成功！')
          return true
        }
      } catch (e) {
        this.showMessage(e.response?.data?.error || '更换失败')
      }
      return false
    },

    async dailyCheckin() {
      try {
        const res = await axios.post('/api/checkin')
        if (res.data.success) {
          this.player.coins = res.data.coins
          this.showMessage(`签到成功！获得 ${res.data.reward} 金币！`)
          await this.fetchTasks()
          return true
        }
      } catch (e) {
        this.showMessage(e.response?.data?.error || '签到失败')
      }
      return false
    },

    async advanceDay() {
      try {
        const res = await axios.post('/api/advance-day')
        if (res.data.success) {
          this.player.coins = res.data.coins
          await this.fetchPets()
          await this.fetchDiary()
          this.showMessage(res.data.message)
          return true
        }
      } catch (e) {
        this.showMessage(e.response?.data?.error || '操作失败')
      }
      return false
    },

    async storePet(petId) {
      try {
        await axios.post(`/api/pets/${petId}/store`)
        await this.fetchPets()
        await this.fetchStoredPets()
        this.showMessage('宠物已寄存')
        return true
      } catch (e) {
        this.showMessage(e.response?.data?.error || '操作失败')
      }
      return false
    },

    async takeBackPet(petId) {
      try {
        await axios.post(`/api/pets/${petId}/take-back`)
        await this.fetchPets()
        await this.fetchStoredPets()
        this.showMessage('宠物已取回')
        return true
      } catch (e) {
        this.showMessage(e.response?.data?.error || '操作失败')
      }
      return false
    },

    async giveAwayPet(petId) {
      try {
        const res = await axios.post(`/api/pets/${petId}/give-away`)
        if (res.data.success) {
          this.player.coins = res.data.coins
          await this.fetchPets()
          await this.fetchStoredPets()
          this.showMessage(`已赠送宠物，获得 ${res.data.bonus} 金币感谢金！`)
          return true
        }
      } catch (e) {
        this.showMessage(e.response?.data?.error || '操作失败')
      }
      return false
    },

    async deletePet(petId) {
      try {
        await axios.delete(`/api/pets/${petId}`)
        await this.fetchPets()
        this.showMessage('宠物已放生')
        return true
      } catch (e) {
        this.showMessage(e.response?.data?.error || '操作失败')
      }
      return false
    },

    async fetchTasks() {
      try {
        const res = await axios.get('/api/tasks')
        this.tasks = res.data
      } catch (e) {
        console.error(e)
      }
    },

    async claimTask(taskId) {
      try {
        const res = await axios.post(`/api/tasks/${taskId}/claim`)
        if (res.data.success) {
          this.player.coins = res.data.coins
          await this.fetchTasks()
          await this.fetchInventory()
          let msg = `领取奖励：${res.data.reward_coins} 金币`
          if (res.data.reward_item) {
            msg += ` + 1个物品`
          }
          this.showMessage(msg)
          return true
        }
      } catch (e) {
        this.showMessage(e.response?.data?.error || '领取失败')
      }
      return false
    },

    async fetchExplorations() {
      try {
        const res = await axios.get('/api/explorations')
        this.explorations = res.data
      } catch (e) {
        console.error(e)
      }
    },

    async fetchExplorationPlaces() {
      try {
        const res = await axios.get('/api/exploration/places')
        this.explorationPlaces = res.data
      } catch (e) {
        console.error(e)
      }
    },

    async startExploration(petIds, placeId) {
      try {
        const res = await axios.post('/api/exploration/start', {
          pet_ids: petIds,
          place_id: placeId
        })
        if (res.data.success) {
          await this.fetchPets()
          await this.fetchExplorations()
          this.showMessage('探险队伍出发啦！')
          return true
        }
      } catch (e) {
        this.showMessage(e.response?.data?.error || '出发失败')
      }
      return false
    },

    async claimExploration(expId) {
      try {
        const res = await axios.post(`/api/exploration/${expId}/claim`)
        if (res.data.success) {
          this.player.coins = res.data.coins
          await this.fetchPets()
          await this.fetchExplorations()
          await this.fetchInventory()
          let msg = `探险归来！获得 ${res.data.reward_coins} 金币`
          if (res.data.reward_items?.length) {
            msg += ` + ${res.data.reward_items.length} 个物品`
          }
          this.showMessage(msg)
          return true
        }
      } catch (e) {
        this.showMessage(e.response?.data?.error || '领取失败')
      }
      return false
    },

    async fetchStoredPets() {
      try {
        const res = await axios.get('/api/pets/stored')
        this.storedPets = res.data
      } catch (e) {
        console.error(e)
      }
    },

    async interactPets(petId, targetId, type = 'play') {
      try {
        const res = await axios.post(`/api/pets/${petId}/interact`, {
          target_id: targetId,
          type
        })
        if (res.data.success) {
          this.player.coins = res.data.coins
          await this.fetchPets()
          await this.fetchDiary()
          this.showMessage(`${res.data.message} 获得 ${res.data.coin_reward} 金币！`)
          return true
        }
      } catch (e) {
        this.showMessage(e.response?.data?.error || '互动失败')
      }
      return false
    },

    async interactPetsRaw(petId, targetId, type = 'play') {
      const res = await axios.post(`/api/pets/${petId}/interact`, {
        target_id: targetId,
        type
      })
      return res.data
    },

    showMessage(msg) {
      this.message = msg
      setTimeout(() => {
        this.message = null
      }, 2000)
    }
  }
})
