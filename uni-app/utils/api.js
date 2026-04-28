import config from './config'

const TOKEN_KEY = 'token'
const USER_INFO_KEY = 'userInfo'

function getFullUrl(path) {
  return config.baseUrl + config.apiPrefix + path
}

function request(options) {
  const token = uni.getStorageSync(TOKEN_KEY)
  const header = {
    'Content-Type': 'application/json',
    ...options.header,
  }
  if (token) {
    header['Authorization'] = 'Bearer ' + token
  }

  return new Promise((resolve, reject) => {
    uni.request({
      url: getFullUrl(options.url),
      method: options.method || 'GET',
      data: options.data,
      header,
      timeout: options.timeout || config.requestTimeout,
      success(res) {
        const data = res.data
        const errorMsg = data.msg || ''

        const isTokenExpired =
          data.code === 401 ||
          errorMsg.includes('token expired') ||
          errorMsg.includes('INVALID LOGIN') ||
          errorMsg.includes('access token') ||
          errorMsg.includes('登录已过期')

        if (isTokenExpired) {
          uni.removeStorageSync(TOKEN_KEY)
          uni.removeStorageSync(USER_INFO_KEY)
          uni.showToast({ title: '登录已过期，请重新登录', icon: 'none' })
          setTimeout(() => {
            uni.reLaunch({ url: '/pages/login/login' })
          }, 1500)
          reject(new Error(data.msg || '未登录'))
          return
        }

        if (data.code !== 200) {
          const err = new Error(data.msg || '请求失败')
          err.code = data.code
          reject(err)
          return
        }
        resolve(data)
      },
      fail(err) {
        const msg = err.errMsg || ''
        if (msg.includes('timeout')) {
          reject(new Error('请求超时，请检查网络'))
        } else {
          reject(new Error('网络请求失败'))
        }
      },
    })
  })
}

export function get(url, data, options) {
  return request({ url, method: 'GET', data, ...options })
}

export function post(url, data, options) {
  return request({ url, method: 'POST', data, ...options })
}

export function put(url, data, options) {
  return request({ url, method: 'PUT', data, ...options })
}

export function del(url, data, options) {
  return request({ url, method: 'DELETE', data, ...options })
}

export function getImageUrl(path) {
  if (!path) return ''
  if (path.startsWith('http')) return path
  return config.baseUrl + path
}
