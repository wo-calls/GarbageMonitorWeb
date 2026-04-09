import { request } from './request'
import type { AxiosRequestConfig } from 'axios'
import {
  mockLogin as mockUserLogin,
  mockRegister as mockUserRegister,
  mockLogout as mockUserLogout,
  mockUpdatePassword as mockUserUpdatePassword,
  mockGetUserList as mockUserGetUserList,
  mockGetUserInfo as mockUserGetUserInfo,
  mockAddUser,
  mockUpdateUser,
  mockDeleteUser,
  mockResetPassword,
  mockUpdateUserStatus
} from './mockUser'
import type { UserQueryParams, UserForm, UserInfo, LoginResponse } from '@/types/user'
import type { PageVO } from '@/types/common'

const useMock = import.meta.env.VITE_MOCK === 'true'

// 登录
export const login = async (username: string, password: string) => {
  if (useMock) return mockUserLogin(username, password)
  const res = await request.post<LoginResponse>('/user/login', { username, password })
  return res
}

// 注册
export const register = (data: { username: string; password: string }) => {
  if (useMock) return mockUserRegister(data)
  return request.post('/user/register', data)
}

// 退出登录
export const logout = () => {
  if (useMock) return mockUserLogout()
  return request.post('/user/logout')
}

// 更新当前用户资料（个人中心用，无需管理员）
export const updateProfile = (data: { realName?: string; phone?: string; email?: string; avatarUrl?: string; avatar?: string }) => {
  return request.put<void>('/user/profile', data)
}

// 修改密码
export const updatePassword = (data: {
  id: number
  oldPassword: string
  newPassword: string
}) => {
  if (useMock) return mockUserUpdatePassword(data)
  return request.post('/user/password', data)
}

// 获取用户列表
export const getUserList = (params: UserQueryParams, config?: AxiosRequestConfig) => {
  if (useMock) return mockUserGetUserList(params)
  return request.get<PageVO<UserInfo>>('/user/page', { params, ...config })
}

// 获取用户详情
export const getUserInfo = (id: number) => {
  if (useMock) return mockUserGetUserInfo(id)
  return request.get<UserInfo>(`/user/${id}`)
}

// 新增用户
export const addUser = (data: UserForm) => {
  if (useMock) return mockAddUser()
  return request.post<void>('/user', data)
}

// 修改用户
export const updateUser = (data: UserForm) => {
  if (useMock) return mockUpdateUser()
  return request.put<void>('/user', data)
}

// 删除用户
export const deleteUser = (id: number) => {
  if (useMock) return mockDeleteUser()
  return request.delete<void>(`/user/${id}`)
}

// 重置密码
export const resetPassword = (id: number) => {
  if (useMock) return mockResetPassword()
  return request.put<void>(`/user/${id}/reset-password`)
}

// 更新用户状态
export const updateUserStatus = (data: { id: number; status: number }) => {
  if (useMock) return mockUpdateUserStatus()
  return request.put<void>(`/user/${data.id}/status`, { status: data.status })
}

// 管理端统计（控制台四宫格）
export interface AdminStats {
  userCount: number
  cameraCount: number
  recordCount: number
  onlineCameraCount: number
}

export const getAdminStats = (config?: AxiosRequestConfig) => {
  return request.get<AdminStats>('/admin/stats', config)
} 