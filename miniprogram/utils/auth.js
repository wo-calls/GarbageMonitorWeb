const TOKEN_KEY = 'token'
const USER_INFO_KEY = 'userInfo'

function getToken() {
  return wx.getStorageSync(TOKEN_KEY) || null
}

function isLoggedIn() {
  return !!wx.getStorageSync(TOKEN_KEY)
}

function getUserInfo() {
  const raw = wx.getStorageSync(USER_INFO_KEY)
  if (!raw) return null
  try {
    return typeof raw === 'string' ? JSON.parse(raw) : raw
  } catch (e) {
    return null
  }
}

function setLoginInfo(token, userInfo) {
  wx.setStorageSync(TOKEN_KEY, token)
  wx.setStorageSync(USER_INFO_KEY, JSON.stringify(userInfo))
}

function clearLoginInfo() {
  wx.removeStorageSync(TOKEN_KEY)
  wx.removeStorageSync(USER_INFO_KEY)
}

function logout() {
  clearLoginInfo()
  wx.reLaunch({ url: '/pages/login/login' })
}

module.exports = {
  getToken,
  isLoggedIn,
  getUserInfo,
  setLoginInfo,
  clearLoginInfo,
  logout,
}
