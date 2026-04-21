import { defineStore } from 'pinia'

export const useLayoutStore = defineStore('layout', {
  state: () => ({
    widgets: []
  }),
  actions: {
    setWidgets(widgets) {
      this.widgets = Array.isArray(widgets) ? widgets : []
    },
    addWidget(widget) {
      this.widgets.push(widget)
    },
    removeWidget(id) {
      this.widgets = this.widgets.filter((w) => w.id !== id)
    }
  }
})

