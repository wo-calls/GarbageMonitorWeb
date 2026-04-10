Component({
  options: {
    multipleSlots: true,
  },

  properties: {
    extClass: {
      type: String,
      value: '',
    },
    title: {
      type: String,
      value: '',
    },
    background: {
      type: String,
      value: '#ffffff',
    },
    color: {
      type: String,
      value: '#1a1a1a',
    },
    back: {
      type: Boolean,
      value: true,
    },
    loading: {
      type: Boolean,
      value: false,
    },
    homeButton: {
      type: Boolean,
      value: false,
    },
    animated: {
      type: Boolean,
      value: true,
    },
    show: {
      type: Boolean,
      value: true,
      observer: '_showChange',
    },
    delta: {
      type: Number,
      value: 1,
    },
  },

  data: {
    displayStyle: '',
    backIconPath: '/images/icon-back.svg',
    ios: true,
    innerPaddingRight: '',
    leftWidth: '',
    safeAreaTop: '',
  },

  lifetimes: {
    attached() {
      try {
        const rect = wx.getMenuButtonBoundingClientRect()
        const sysInfo = wx.getSystemInfoSync()
        const platform = sysInfo.platform
        const isAndroid = platform === 'android'
        const isDevtools = platform === 'devtools'
        const windowWidth = sysInfo.windowWidth
        const safeArea = sysInfo.safeArea || { top: 0 }
        const top = safeArea.top || 0

        this.setData({
          ios: !isAndroid,
          innerPaddingRight: `padding-right: ${windowWidth - rect.left}px`,
          leftWidth: `width: ${windowWidth - rect.left}px`,
          safeAreaTop: isDevtools || isAndroid
            ? `height: calc(var(--nav-height) + ${top}px); padding-top: ${top}px`
            : '',
        })
      } catch (e) {
        this.setData({
          ios: true,
          innerPaddingRight: '',
          leftWidth: '',
          safeAreaTop: '',
        })
      }
    },
  },

  methods: {
    _showChange(show) {
      const animated = this.data.animated
      let displayStyle = ''
      if (animated) {
        displayStyle = `opacity: ${show ? '1' : '0'};transition:opacity 0.5s;`
      } else {
        displayStyle = `display: ${show ? '' : 'none'}`
      }
      this.setData({ displayStyle })
    },

    back() {
      if (this.data.delta) {
        wx.navigateBack({ delta: this.data.delta })
      }
      this.triggerEvent('back', { delta: this.data.delta }, {})
    },

    home() {
      this.triggerEvent('home', {}, {})
    },
  },
})
