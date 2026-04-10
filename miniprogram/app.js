const auth = require('./utils/auth')

App({
  globalData: {
    userInfo: null,
    token: null,
  },

  onLaunch() {
    this._restoreLoginState()
  },

  _restoreLoginState() {
    const token = auth.getToken()
    const userInfo = auth.getUserInfo()
    if (token && userInfo) {
      this.globalData.token = token
      this.globalData.userInfo = userInfo
    }
  },

  checkLogin() {
    return auth.isLoggedIn()
  },

  setLoginInfo(token, userInfo) {
    this.globalData.token = token
    this.globalData.userInfo = userInfo
    auth.setLoginInfo(token, userInfo)
  },

  logout() {
    this.globalData.token = null
    this.globalData.userInfo = null
    auth.logout()
  },
})
