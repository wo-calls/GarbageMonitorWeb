// 用户信息
export interface UserInfo {
  id: number
  username: string
  realName: string
  phone: string | null
  email: string | null
  role: number
  status: number
  avatarBucket?: string
  avatarObjectKey?: string
  avatarUrl?: string
  createTime?: string
  updateTime?: string
}

// 登录响应
export interface LoginResponse {
  userInfo: UserInfo
  token: string
}

// 用户角色
export enum UserRole {
  USER = 0,
  ADMIN = 1,
}

// 用户状态
export enum UserStatus {
  DISABLED = 0,
  ENABLED = 1,
}

// 用户列表查询参数
export interface UserQueryParams {
  current: number
  size: number
  username?: string
  realName?: string
  phone?: string
  email?: string
  role?: number
  status?: number
  createTimeStart?: string
  createTimeEnd?: string
}

// 用户表单数据
export interface UserForm {
  id?: number
  username?: string
  password?: string
  realName?: string
  phone?: string
  email?: string
  role?: number
  status?: number
  avatarBucket?: string
  avatarObjectKey?: string
} 