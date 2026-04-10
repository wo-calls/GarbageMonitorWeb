function isEmpty(value) {
  return value === undefined || value === null || String(value).trim() === ''
}

function validateUsername(username) {
  const trimmed = String(username || '').trim()
  if (!trimmed) return '请输入用户名'
  if (trimmed.length < 2) return '用户名至少2个字符'
  if (trimmed.length > 50) return '用户名不超过50个字符'
  return ''
}

function validatePassword(password) {
  if (!password) return '请输入密码'
  if (password.length < 6) return '密码至少6个字符'
  if (password.length > 50) return '密码不超过50个字符'
  return ''
}

function validateConfirmPassword(password, confirmPassword) {
  if (!confirmPassword) return '请确认密码'
  if (password !== confirmPassword) return '两次密码输入不一致'
  return ''
}

function validateEmail(email) {
  if (!email) return ''
  const trimmed = email.trim()
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmed)) return '邮箱格式不正确'
  return ''
}

function validatePhone(phone) {
  if (!phone) return ''
  const trimmed = phone.trim()
  if (!/^1[3-9]\d{9}$/.test(trimmed)) return '手机号格式不正确'
  return ''
}

function validateForm(rules) {
  for (const rule of rules) {
    if (rule) return rule
  }
  return ''
}

module.exports = {
  isEmpty,
  validateUsername,
  validatePassword,
  validateConfirmPassword,
  validateEmail,
  validatePhone,
  validateForm,
}
