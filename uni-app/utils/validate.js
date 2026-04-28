export function isEmpty(value) {
  return value === undefined || value === null || String(value).trim() === ''
}

export function validateUsername(username) {
  const trimmed = String(username || '').trim()
  if (!trimmed) return '请输入用户名'
  if (trimmed.length < 2) return '用户名至少2个字符'
  if (trimmed.length > 50) return '用户名不超过50个字符'
  return ''
}

export function validatePassword(password) {
  if (!password) return '请输入密码'
  if (password.length < 6) return '密码至少6个字符'
  if (password.length > 50) return '密码不超过50个字符'
  return ''
}

export function validateConfirmPassword(password, confirmPassword) {
  if (!confirmPassword) return '请确认密码'
  if (password !== confirmPassword) return '两次密码输入不一致'
  return ''
}

export function validateEmail(email) {
  if (!email) return ''
  const trimmed = email.trim()
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmed)) return '邮箱格式不正确'
  return ''
}

export function validatePhone(phone) {
  if (!phone) return ''
  const trimmed = phone.trim()
  if (!/^1[3-9]\d{9}$/.test(trimmed)) return '手机号格式不正确'
  return ''
}

export function validateForm(rules) {
  for (const rule of rules) {
    if (rule) return rule
  }
  return ''
}
