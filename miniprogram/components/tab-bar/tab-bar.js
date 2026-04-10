const { IMAGE } = require('../../utils/constants')

Component({
  properties: {
    active: {
      type: String,
      value: 'index',
    },
  },

  data: {
    taskIcon: IMAGE.iconTask,
    taskIconActive: IMAGE.iconTaskActive,
    profileIcon: IMAGE.iconProfile,
    profileIconActive: IMAGE.iconProfileActive,
  },

  methods: {
    switchTab(e) {
      const page = e.currentTarget.dataset.page
      if (page === this.data.active) return
      const url = page === 'index' ? '/pages/index/index' : '/pages/profile/profile'
      wx.reLaunch({ url })
    },
  },
})
