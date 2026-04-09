const config = require('./config')

function getFullUrl(path) {
  return config.baseUrl + config.apiPrefix + path
}

function request(options) {
  const token = wx.getStorageSync('token')
  const header = {
    'Content-Type': 'application/json',
    ...options.header,
  }
  if (token) {
    header['Authorization'] = 'Bearer ' + token
  }
  return new Promise((resolve, reject) => {
    wx.request({
      url: getFullUrl(options.url),
      method: options.method || 'GET',
      data: options.data,
      header,
      success(res) {
        const data = res.data
        if (data.code === 401) {
          wx.removeStorageSync('token')
          wx.removeStorageSync('userInfo')
          wx.reLaunch({ url: '/pages/login/login' })
          reject(new Error(data.msg || '未登录'))
          return
        }
        if (data.code !== 200) {
          reject(new Error(data.msg || '请求失败'))
          return
        }
        resolve(data)
      },
      fail(err) {
        reject(new Error('网络请求失败'))
      }
    })
  })
}

function get(url, data) {
  return request({ url, method: 'GET', data })
}

function post(url, data) {
  return request({ url, method: 'POST', data })
}

function put(url, data) {
  return request({ url, method: 'PUT', data })
}

function del(url, data) {
  return request({ url, method: 'DELETE', data })
}

function getImageUrl(path) {
  if (!path) return ''
  if (path.startsWith('http')) return path
  return config.baseUrl + path
}

module.exports = { request, get, post, put, del, getImageUrl }