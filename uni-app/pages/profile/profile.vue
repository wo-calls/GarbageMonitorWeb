<template>
	<view class="page-wrapper">
		<custom-navbar title="个人中心" :back="false" color="black" background="#fff"></custom-navbar>
		<view class="page-container">
			<view class="tab-content">
				<scroll-view
					class="profile-scroll"
					scroll-y
					:style="{ height: scrollHeight }"
					:refresher-enabled="true"
					:refresher-triggered="refreshing"
					@refresherrefresh="onRefresh"
				>
					<view v-if="loading" class="state-wrap">
						<view class="loading-spinner"></view>
						<text class="state-text">加载中...</text>
					</view>

					<view v-else class="profile-page fade-in">
						<view class="profile-hero">
							<view class="profile-hero__bg"></view>
							<view class="profile-hero__card card">
								<view class="avatar-wrap">
									<view class="avatar-ring">
										<image class="avatar-img" :src="avatarPath" mode="aspectFit"></image>
									</view>
								</view>
								<view class="user-info">
									<text class="username">{{ userInfo.realName || userInfo.username || '用户' }}</text>
									<view class="role-pill">
										<text class="user-role">{{ userInfo.role === 1 ? '管理员' : '清扫人员' }}</text>
									</view>
								</view>
							</view>
						</view>

						<view class="stats-card card">
							<view class="stats-item">
								<text class="stats-number">{{ stats.total }}</text>
								<text class="stats-label">全部任务</text>
							</view>
							<view class="stats-divider"></view>
							<view class="stats-item stats-item--pending">
								<text class="stats-number stats-number--pending">{{ stats.pending }}</text>
								<text class="stats-label">待处理</text>
							</view>
							<view class="stats-divider"></view>
							<view class="stats-item stats-item--done">
								<text class="stats-number stats-number--done">{{ stats.done }}</text>
								<text class="stats-label">已完成</text>
							</view>
						</view>

						<view class="section">
							<view class="section-title-row">
								<view class="section-bar"></view>
								<text class="section-title-text">账号信息</text>
							</view>
							<view class="info-card card">
								<view class="info-row">
									<view class="info-row__left">
										<text class="info-label">用户名</text>
									</view>
									<text class="info-value">{{ userInfo.username || '—' }}</text>
								</view>
								<view class="info-row">
									<view class="info-row__left">
										<text class="info-label">真实姓名</text>
									</view>
									<text class="info-value">{{ userInfo.realName || '—' }}</text>
								</view>
								<view class="info-row">
									<view class="info-row__left">
										<text class="info-label">手机号</text>
									</view>
									<text class="info-value">{{ userInfo.phone || '—' }}</text>
								</view>
								<view class="info-row">
									<view class="info-row__left">
										<text class="info-label">邮箱</text>
									</view>
									<text class="info-value info-value--break">{{ userInfo.email || '—' }}</text>
								</view>
								<view class="info-row info-row--last">
									<view class="info-row__left">
										<text class="info-label">注册时间</text>
									</view>
									<text class="info-value info-value--muted">{{ userInfo.displayCreateTime || '—' }}</text>
								</view>
							</view>
						</view>

						<view class="section">
							<view class="section-title-row">
								<view class="section-bar"></view>
								<text class="section-title-text">安全与设置</text>
							</view>
							<view class="action-card card">
								<view class="action-item" hover-class="action-item--active" :hover-stay-time="100" @tap="goChangePassword">
									<view class="action-item__left">
										<view class="action-icon action-icon--lock">
											<image class="action-icon-img" src="/static/images/icon-lock.svg" mode="aspectFit"></image>
										</view>
										<text class="action-text">修改密码</text>
									</view>
									<view class="action-arrow">
										<image class="arrow-img" src="/static/images/icon-back.svg" mode="aspectFit" style="transform: rotate(180deg);"></image>
									</view>
								</view>
							</view>
						</view>

						<view class="logout-wrap">
							<button class="btn-danger" @tap="handleLogout">退出登录</button>
						</view>

						<view class="page-footer-space"></view>
					</view>
				</scroll-view>
			</view>

			<tab-bar active="profile"></tab-bar>
		</view>
	</view>
</template>

<script>
	import { get } from '@/utils/api.js'
	import { formatDateTime } from '@/utils/format.js'
	import { IMAGE } from '@/utils/constants.js'
	import { isLoggedIn } from '@/utils/auth.js'

	export default {
		data() {
			return {
				userInfo: {
					username: '',
					realName: '',
					phone: '',
					email: '',
					role: 0,
					createTime: '',
					displayCreateTime: '—',
				},
				loading: true,
				refreshing: false,
				scrollHeight: '100%',
				stats: {
					total: 0,
					pending: 0,
					done: 0,
				},
				avatarPath: IMAGE.iconProfileActive,
			}
		},
		onLoad() {
			if (!isLoggedIn()) {
				uni.reLaunch({ url: '/pages/login/login' })
				return
			}
		},
		onShow() {
			this.loadProfile()
			this.loadStats()
		},
		onReady() {
			this.calcScrollHeight()
		},
		methods: {
			calcScrollHeight() {
				const query = uni.createSelectorQuery().in(this)
				query.select('.tab-content').boundingClientRect((res) => {
					if (res && res.height > 0) {
						this.scrollHeight = res.height + 'px'
					}
				}).exec()
			},
			onRefresh() {
				this.refreshing = true
				Promise.all([this.loadProfile(), this.loadStats()])
					.finally(() => { this.refreshing = false })
			},
			async loadProfile() {
				try {
					const res = await get('/user/profile')
					const raw = res.data || {}
					this.userInfo = {
						...raw,
						displayCreateTime: formatDateTime(raw.createTime),
					}
					this.loading = false
				} catch (err) {
					this.loading = false
					this.userInfo = {
						username: '',
						realName: '',
						phone: '',
						email: '',
						role: 0,
						createTime: '',
						displayCreateTime: '—',
					}
					uni.showToast({ title: err.message || '加载失败', icon: 'none' })
				}
			},
			async loadStats() {
				try {
					const res = await get('/detection/record/page', {
						current: 1,
						size: 1,
						notifiedOnly: true,
					})
					const total = res.data.total || 0

					const pendingRes = await get('/detection/record/page', {
						current: 1,
						size: 1,
						processed: 0,
						notifiedOnly: true,
					})
					const pending = pendingRes.data.total || 0

					this.stats = {
						total,
						pending,
						done: total - pending,
					}
				} catch (err) { /* stats are non-critical */ }
			},
			handleLogout() {
				uni.showModal({
					title: '确认退出',
					content: '确定要退出登录吗？',
					confirmColor: '#fa5151',
					success(res) {
						if (res.confirm) {
							const app = getApp()
							app.logout()
						}
					},
				})
			},
			goChangePassword() {
				uni.showToast({ title: '功能开发中', icon: 'none' })
			},
		},
	}
</script>

<style>
	.page-wrapper {
		height: 100vh;
		display: flex;
		flex-direction: column;
		background-color: var(--color-bg);
	}

	.page-container {
		flex: 1;
		display: flex;
		flex-direction: column;
		overflow: hidden;
	}

	.tab-content {
		flex: 1;
		display: flex;
		flex-direction: column;
		overflow: hidden;
		min-height: 0;
	}

	.profile-scroll {
		width: 100%;
	}

	.state-wrap {
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		padding: 200rpx 0;
		gap: 16rpx;
	}

	.state-text {
		font-size: 26rpx;
		color: var(--color-text-tertiary);
	}

	.profile-page {
		padding: 16rpx 24rpx;
		padding-bottom: calc(16rpx + env(safe-area-inset-bottom));
		box-sizing: border-box;
	}

	.profile-hero {
		position: relative;
		padding-bottom: 8rpx;
	}

	.profile-hero__bg {
		position: absolute;
		left: 50%;
		top: -20rpx;
		transform: translateX(-50%);
		width: 120%;
		height: 220rpx;
		background: radial-gradient(ellipse 80% 100% at 50% 0%, rgba(7, 193, 96, 0.15) 0%, transparent 72%);
		pointer-events: none;
	}

	.profile-hero__card {
		position: relative;
		margin-top: 8rpx;
		padding: 44rpx 32rpx 40rpx;
		display: flex;
		flex-direction: column;
		align-items: center;
	}

	.avatar-wrap {
		margin-bottom: 28rpx;
	}

	.avatar-ring {
		padding: 6rpx;
		border-radius: 50%;
		background: linear-gradient(145deg, rgba(7, 193, 96, 0.35), rgba(7, 193, 96, 0.08));
		box-shadow: 0 8rpx 24rpx rgba(7, 193, 96, 0.2);
	}

	.avatar-img {
		width: 132rpx;
		height: 132rpx;
		border-radius: 50%;
		background-color: var(--color-bg-input);
	}

	.user-info {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 16rpx;
	}

	.username {
		font-size: 38rpx;
		font-weight: 700;
		color: var(--color-text);
		letter-spacing: 0.02em;
	}

	.role-pill {
		padding: 6rpx 24rpx;
		border-radius: var(--radius-full);
		background: var(--color-primary-light);
		border: 1rpx solid rgba(7, 193, 96, 0.2);
	}

	.user-role {
		font-size: 24rpx;
		color: var(--color-primary-dark);
		font-weight: 500;
	}

	.stats-card {
		display: flex;
		flex-direction: row;
		align-items: stretch;
		padding: 28rpx 12rpx;
		margin-top: var(--spacing-md);
		margin-bottom: var(--spacing-lg);
	}

	.stats-item {
		flex: 1;
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		padding: 8rpx 0;
	}

	.stats-number {
		font-size: 44rpx;
		font-weight: 700;
		color: var(--color-text);
		margin-bottom: 10rpx;
		font-variant-numeric: tabular-nums;
		letter-spacing: -0.02em;
	}

	.stats-number--pending {
		color: var(--color-danger);
	}

	.stats-number--done {
		color: var(--color-primary);
	}

	.stats-label {
		font-size: 24rpx;
		color: var(--color-text-tertiary);
	}

	.stats-divider {
		width: 1rpx;
		height: 60rpx;
		background-color: var(--color-border);
	}

	.section {
		margin-bottom: 28rpx;
	}

	.info-card {
		padding: 8rpx 24rpx;
	}

	.info-row {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding: 22rpx 0;
		border-bottom: 1rpx solid var(--color-border-light);
	}

	.info-row--last {
		border-bottom: none;
	}

	.info-row__left {
		flex-shrink: 0;
	}

	.info-label {
		font-size: 28rpx;
		color: var(--color-text-tertiary);
	}

	.info-value {
		font-size: 28rpx;
		color: var(--color-text);
		text-align: right;
		max-width: 60%;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}

	.info-value--break {
		white-space: normal;
		word-break: break-all;
	}

	.info-value--muted {
		color: var(--color-text-tertiary);
	}

	.action-card {
		overflow: hidden;
	}

	.action-item {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding: 28rpx 24rpx;
	}

	.action-item--active {
		background-color: var(--color-bg-input);
	}

	.action-item__left {
		display: flex;
		align-items: center;
		gap: 16rpx;
		flex: 1;
		min-width: 0;
	}

	.action-icon {
		width: 48rpx;
		height: 48rpx;
		border-radius: var(--radius-md);
		display: flex;
		align-items: center;
		justify-content: center;
		flex-shrink: 0;
	}

	.action-icon--lock {
		background-color: var(--color-primary-light);
	}

	.action-icon-img {
		width: 28rpx;
		height: 28rpx;
	}

	.action-text {
		font-size: 30rpx;
		color: var(--color-text);
		white-space: nowrap;
	}

	.action-arrow {
		width: 24rpx;
		height: 24rpx;
		display: flex;
		align-items: center;
		justify-content: center;
		opacity: 0.35;
	}

	.arrow-img {
		width: 12px;
		height: 24rpx;
	}

	.logout-wrap {
		margin-top: 40rpx;
		padding: 0 24rpx;
	}

	.page-footer-space {
		height: 60rpx;
	}
</style>
