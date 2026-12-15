import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '../views/DashboardView.vue'
import SpotDetailView from '../views/SpotDetailView.vue'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'dashboard', component: DashboardView },
    {
      path: '/spots/:id(\\d+)',
      name: 'spot-detail',
      component: SpotDetailView,
      // Pass the id to the view as a number prop instead of reading the route inside it.
      props: (route) => ({ id: Number(route.params.id) }),
    },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})
