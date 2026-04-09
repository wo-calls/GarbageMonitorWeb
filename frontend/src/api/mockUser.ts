/**
 * 无后端时的本地 Mock 用户接口
 * 当 VITE_MOCK=true 时使用，任意用户名/密码（符合表单校验）即可登录
 */
import type { UserInfo, LoginResponse } from '@/types/user'
import type { PageVO } from '@/types/common'

function createMockUser(username: string, role: 0 | 1 = 1): UserInfo {
  return {
    id: 1,
    username,
    realName: '演示用户',
    phone: null,
    email: null,
    role,
    status: 1,
    createTime: new Date().toISOString(),
    updateTime: new Date().toISOString()
  }
}

/** Mock 登录：任意用户名(3-20字符)、密码(6-20字符)均可通过，默认以管理员身份进入 */
export const mockLogin = async (username: string, _password: string): Promise<LoginResponse> => {
  await new Promise((r) => setTimeout(r, 300))
  const userInfo = createMockUser(username, 1)
  return {
    userInfo,
    token: 'mock-jwt-token-no-backend'
  }
}

/** Mock 注册：始终成功 */
export const mockRegister = async (_data: { username: string; password: string }): Promise<void> => {
  await new Promise((r) => setTimeout(r, 300))
}

/** Mock 退出：始终成功 */
export const mockLogout = async (): Promise<void> => {
  await new Promise((r) => setTimeout(r, 100))
}

/** Mock 修改密码：始终成功 */
export const mockUpdatePassword = async (_data: {
  id: number
  oldPassword: string
  newPassword: string
}): Promise<void> => {
  await new Promise((r) => setTimeout(r, 200))
}

/** Mock 用户列表 */
export const mockGetUserList = async (params: { current?: number; size?: number }): Promise<PageVO<UserInfo>> => {
  await new Promise((r) => setTimeout(r, 200))
  const stored = localStorage.getItem('userInfo')
  const userInfo = stored ? (JSON.parse(stored).userInfo as UserInfo) : createMockUser('admin', 1)
  return {
    records: [userInfo],
    total: 1,
    size: params?.size ?? 10,
    current: params?.current ?? 1,
    pages: 1
  }
}

/** Mock 用户详情 */
export const mockGetUserInfo = async (id: number): Promise<UserInfo> => {
  await new Promise((r) => setTimeout(r, 150))
  const stored = localStorage.getItem('userInfo')
  const userInfo = stored ? (JSON.parse(stored).userInfo as UserInfo) : createMockUser('admin', 1)
  return { ...userInfo, id }
}

export const mockAddUser = async (): Promise<void> => {
  await new Promise((r) => setTimeout(r, 200))
}
export const mockUpdateUser = async (): Promise<void> => {
  await new Promise((r) => setTimeout(r, 200))
}
export const mockDeleteUser = async (): Promise<void> => {
  await new Promise((r) => setTimeout(r, 200))
}
export const mockResetPassword = async (): Promise<void> => {
  await new Promise((r) => setTimeout(r, 200))
}
export const mockUpdateUserStatus = async (): Promise<void> => {
  await new Promise((r) => setTimeout(r, 200))
}
