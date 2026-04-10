function pad(n) {
  return n < 10 ? '0' + n : '' + n
}

function formatTime(isoStr) {
  if (!isoStr) return ''
  const d = new Date(isoStr)
  if (Number.isNaN(d.getTime())) return ''
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

function formatDateTime(str) {
  if (!str || str === '-') return '-'
  const s = String(str).trim()
  const d = new Date(s.includes('T') ? s : s.replace(/-/g, '/'))
  if (Number.isNaN(d.getTime())) return s
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

function formatRelativeTime(isoStr) {
  if (!isoStr) return ''
  const now = Date.now()
  const target = new Date(isoStr).getTime()
  if (Number.isNaN(target)) return ''
  const diff = now - target
  if (diff < 0) return '刚刚'
  const minutes = Math.floor(diff / 60000)
  if (minutes < 1) return '刚刚'
  if (minutes < 60) return `${minutes}分钟前`
  const hours = Math.floor(minutes / 60)
  if (hours < 24) return `${hours}小时前`
  const days = Math.floor(hours / 24)
  if (days < 7) return `${days}天前`
  return formatTime(isoStr)
}

function formatCount(count) {
  if (count >= 10000) return (count / 10000).toFixed(1) + 'w'
  if (count >= 1000) return (count / 1000).toFixed(1) + 'k'
  return String(count)
}

module.exports = {
  formatTime,
  formatDateTime,
  formatRelativeTime,
  formatCount,
}
