const TOKEN_KEY = 'token'
const USER_INFO_KEY = 'userInfo'

export function getToken() {
  return uni.getStorageSync(TOKEN_KEY) || null
}

export function isLoggedIn() {
  return !!uni.getStorageSync(TOKEN_KEY)
}

export function getUserInfo() {
  const raw = uni.getStorageSync(USER_INFO_KEY)
  if (!raw) return null
  try {
    return typeof raw === 'string' ? JSON.parse(raw) : raw
  } catch (e) {
    return null
  }
}

export function setLoginInfo(token, userInfo) {
  uni.setStorageSync(TOKEN_KEY, token)
  uni.setStorageSync(USER_INFO_KEY, JSON.stringify(userInfo))
}

export function clearLoginInfo() {
  uni.removeStorageSync(TOKEN_KEY)
  uni.removeStorageSync(USER_INFO_KEY)
}

export function logout() {
  clearLoginInfo()
  uni.reLaunch({ url: '/pages/login/login' })
}
