import { defineStore } from 'pinia'

export const useFiltersStore = defineStore('filters', {
  state: () => ({
    keyword: '',
    star_min: '',
    star_max: '',
    sold_min: '',
    sold_max: '',
    wish_min: '',
    wish_max: '',
    qty_min: '',
    qty_max: ''
  }),
  actions: {
    reset() {
      this.keyword = ''
      this.star_min = ''
      this.star_max = ''
      this.sold_min = ''
      this.sold_max = ''
      this.wish_min = ''
      this.wish_max = ''
      this.qty_min = ''
      this.qty_max = ''
    },
    toQuery() {
      const q = {}
      if (this.keyword) q.keyword = this.keyword
      if (this.star_min !== '' && this.star_min != null) q.star_min = this.star_min
      if (this.star_max !== '' && this.star_max != null) q.star_max = this.star_max
      if (this.sold_min !== '' && this.sold_min != null) q.sold_min = this.sold_min
      if (this.sold_max !== '' && this.sold_max != null) q.sold_max = this.sold_max
      if (this.wish_min !== '' && this.wish_min != null) q.wish_min = this.wish_min
      if (this.wish_max !== '' && this.wish_max != null) q.wish_max = this.wish_max
      if (this.qty_min !== '' && this.qty_min != null) q.qty_min = this.qty_min
      if (this.qty_max !== '' && this.qty_max != null) q.qty_max = this.qty_max
      return q
    }
  }
})
