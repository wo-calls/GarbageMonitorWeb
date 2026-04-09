Component({
  properties: {
    active: {
      type: String,
      value: 'index'
    }
  },
  data: {
    taskIcon: '/images/icon-task.svg',
    taskIconActive: '/images/icon-task-active.svg',
    profileIcon: '/images/icon-profile.svg',
    profileIconActive: '/images/icon-profile-active.svg',
  },
  methods: {
    switchTab(e) {
      const page = e.currentTarget.dataset.page
      if (page === this.data.active) return
      const url = page === 'index' ? '/pages/index/index' : '/pages/profile/profile'
      wx.reLaunch({ url })
    }
  }
})