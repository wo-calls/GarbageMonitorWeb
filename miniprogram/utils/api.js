const config = require('./config')

const TOKEN_KEY = 'token'
const USER_INFO_KEY = 'userInfo'

function getFullUrl(path) {
  return config.baseUrl + config.apiPrefix + path
}

function request(options) {
  const token = wx.getStorageSync(TOKEN_KEY)
  const header = {
    'Content-Type': 'application/json',
    ...options.header,
  }
  if (token) {
    header['Authorization'] = 'Bearer ' + token
  }

  return new Promise((resolve, reject) => {
    const task = wx.request({
      url: getFullUrl(options.url),
      method: options.method || 'GET',
      data: options.data,
      header,
      timeout: options.timeout || config.requestTimeout,
      success(res) {
        const data = res.data
        if (data.code === 401) {
          wx.removeStorageSync(TOKEN_KEY)
          wx.removeStorageSync(USER_INFO_KEY)
          wx.reLaunch({ url: '/pages/login/login' })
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

    if (options.abortSignal) {
      options.abortSignal.addEventListener('abort', () => {
        task.abort()
        reject(new Error('请求已取消'))
      })
    }
  })
}

function get(url, data, options) {
  return request({ url, method: 'GET', data, ...options })
}

function post(url, data, options) {
  return request({ url, method: 'POST', data, ...options })
}

function put(url, data, options) {
  return request({ url, method: 'PUT', data, ...options })
}

function del(url, data, options) {
  return request({ url, method: 'DELETE', data, ...options })
}

function getImageUrl(path) {
  if (!path) return ''
  if (path.startsWith('http')) return path
  return config.baseUrl + path
}

module.exports = { request, get, post, put, del, getImageUrl }
