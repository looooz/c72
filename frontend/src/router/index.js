import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import PetSelect from '../views/PetSelect.vue'

const routes = [
  { path: '/', name: 'Home', component: Home },
  { path: '/select', name: 'PetSelect', component: PetSelect }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
