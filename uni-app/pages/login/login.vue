<template>
	<view class="page-wrapper">
		<custom-navbar title="登录" :back="false" color="black" background="#f5f6f8"></custom-navbar>
		<scroll-view class="scrollarea" scroll-y>
			<view class="login-page fade-in">
				<view class="login-hero">
					<view class="hero-bg"></view>
					<view class="hero-content">
						<view class="logo-ring">
							<image class="logo-img" :src="logoPath" mode="aspectFit"></image>
						</view>
						<text class="hero-title">垃圾清扫助手</text>
						<text class="hero-subtitle">守护城市环境，共建美好家园</text>
					</view>
				</view>

				<view class="login-card card">
					<view class="form-field">
						<view class="field-icon">
							<image class="field-icon-img" :src="userIconPath" mode="aspectFit"></image>
						</view>
						<input
							class="field-input"
							placeholder="请输入用户名"
							placeholder-class="field-placeholder"
							:value="username"
							@input="onInputUsername"
							maxlength="50"
						/>
					</view>

					<view class="form-field">
						<view class="field-icon">
							<image class="field-icon-img" :src="lockIconPath" mode="aspectFit"></image>
						</view>
						<input
							class="field-input field-input--password"
							placeholder="请输入密码"
							placeholder-class="field-placeholder"
							:password="!showPassword"
							:value="password"
							@input="onInputPassword"
							@confirm="handleLogin"
							maxlength="50"
						/>
						<view class="field-toggle" @tap="togglePassword">
							<text class="field-toggle-text">{{ showPassword ? '隐藏' : '显示' }}</text>
						</view>
					</view>

					<button class="btn-login" :loading="loading" :disabled="loading" @tap="handleLogin">
						登 录
					</button>
				</view>

				<view class="login-footer">
					<text class="footer-text">还没有账号？</text>
					<text class="footer-link" @tap="goRegister">立即注册</text>
				</view>
			</view>
		</scroll-view>
	</view>
</template>

<script>
	import { get, post } from '@/utils/api.js'
	import { validateUsername, validatePassword, validateForm } from '@/utils/validate.js'
	import { IMAGE } from '@/utils/constants.js'
	import { isLoggedIn, setLoginInfo } from '@/utils/auth.js'

	export default {
		data() {
			return {
				username: '',
				password: '',
				loading: false,
				showPassword: false,
				logoPath: IMAGE.logo,
				userIconPath: IMAGE.iconUser,
				lockIconPath: IMAGE.iconLock,
			}
		},
		onLoad() {
			if (isLoggedIn()) {
				uni.reLaunch({ url: '/pages/index/index' })
			}
		},
		methods: {
			onInputUsername(e) {
				this.username = e.detail.value
			},
			onInputPassword(e) {
				this.password = e.detail.value
			},
			togglePassword() {
				this.showPassword = !this.showPassword
			},
			async handleLogin() {
				const { username, password } = this
				const error = validateForm([
					validateUsername(username),
					validatePassword(password),
				])
				if (error) {
					uni.showToast({ title: error, icon: 'none' })
					return
				}

				this.loading = true
				try {
					const res = await post('/user/login', {
						username: username.trim(),
						password,
					})
					const app = getApp()
					app.setLoginInfo(res.data.token, res.data.userInfo)
					uni.showToast({ title: '登录成功', icon: 'success' })
					setTimeout(() => {
						uni.reLaunch({ url: '/pages/index/index' })
					}, 800)
				} catch (err) {
					uni.showToast({ title: err.message || '登录失败', icon: 'none' })
				} finally {
					this.loading = false
				}
			},
			goRegister() {
				uni.navigateTo({ url: '/pages/register/register' })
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

	.scrollarea {
		flex: 1;
	}

	.login-page {
		position: relative;
		padding: 0 32rpx 60rpx;
		min-height: 100%;
		box-sizing: border-box;
	}

	.login-hero {
		position: relative;
		padding: 80rpx 0 60rpx;
		display: flex;
		flex-direction: column;
		align-items: center;
	}

	.hero-bg {
		position: absolute;
		left: 50%;
		top: -40rpx;
		transform: translateX(-50%);
		width: 140%;
		height: 400rpx;
		background: radial-gradient(
			ellipse 70% 100% at 50% 0%,
			rgba(7, 193, 96, 0.15) 0%,
			rgba(7, 193, 96, 0.05) 40%,
			transparent 70%
		);
		pointer-events: none;
	}

	.hero-content {
		position: relative;
		display: flex;
		flex-direction: column;
		align-items: center;
	}

	.logo-ring {
		padding: 8rpx;
		border-radius: 40rpx;
		background: linear-gradient(145deg, rgba(7, 193, 96, 0.4), rgba(7, 193, 96, 0.1));
		box-shadow: 0 16rpx 48rpx rgba(7, 193, 96, 0.25);
		margin-bottom: 32rpx;
	}

	.logo-img {
		width: 136rpx;
		height: 136rpx;
		border-radius: 32rpx;
		background: #fff;
	}

	.hero-title {
		font-size: 44rpx;
		font-weight: 700;
		color: var(--color-text);
		margin-bottom: 12rpx;
		letter-spacing: 0.03em;
	}

	.hero-subtitle {
		font-size: 26rpx;
		color: var(--color-text-tertiary);
		letter-spacing: 0.06em;
	}

	.login-card {
		padding: 36rpx 28rpx 32rpx;
	}

	.form-field {
		position: relative;
		display: flex;
		flex-direction: row;
		align-items: center;
		height: 96rpx;
		padding: 0 24rpx 0 20rpx;
		background: var(--color-bg-input);
		border-radius: var(--radius-md);
		border: 2rpx solid transparent;
		margin-bottom: 24rpx;
		transition: border-color 0.2s ease;
	}

	.form-field:focus-within {
		border-color: var(--color-primary);
	}

	.field-icon {
		width: 44rpx;
		height: 44rpx;
		margin-right: 20rpx;
		flex-shrink: 0;
		display: flex;
		align-items: center;
		justify-content: center;
		background: var(--color-primary-light);
		border-radius: var(--radius-sm);
	}

	.field-icon-img {
		width: 24rpx;
		height: 24rpx;
	}

	.field-input {
		flex: 1;
		font-size: 30rpx;
		color: var(--color-text);
		height: 100%;
		background: transparent;
		border: none;
		padding: 0;
	}

	.field-placeholder {
		color: var(--color-text-placeholder);
	}

	.field-input--password {
		padding-right: 80rpx;
	}

	.field-toggle {
		position: absolute;
		right: 20rpx;
		top: 50%;
		transform: translateY(-50%);
		padding: 8rpx 16rpx;
	}

	.field-toggle-text {
		font-size: 26rpx;
		color: var(--color-primary);
		font-weight: 500;
	}

	.btn-login {
		background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-primary-dark) 100%);
		color: #fff;
		border: none;
		border-radius: var(--radius-lg);
		padding: 28rpx 0;
		font-size: 34rpx;
		font-weight: 600;
		text-align: center;
		line-height: 1;
		letter-spacing: 0.06em;
		box-shadow: 0 8rpx 28rpx rgba(7, 193, 96, 0.3);
		margin-top: 8rpx;
	}

	.btn-login::after {
		border: none;
	}

	.btn-login[disabled] {
		opacity: 0.5;
		box-shadow: none;
	}

	.login-footer {
		margin-top: 48rpx;
		display: flex;
		justify-content: center;
		align-items: center;
		gap: 8rpx;
	}

	.footer-text {
		font-size: 28rpx;
		color: var(--color-text-tertiary);
	}

	.footer-link {
		font-size: 28rpx;
		color: var(--color-primary);
		font-weight: 600;
	}
</style>
