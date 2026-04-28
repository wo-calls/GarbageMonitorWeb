<template>
	<view class="page-wrapper">
		<custom-navbar title="注册" :back="true" color="black" background="#f5f6f8"></custom-navbar>
		<scroll-view class="scrollarea" scroll-y>
			<view class="register-page fade-in">
				<view class="register-header">
					<view class="header-bg"></view>
					<view class="header-content">
						<text class="header-title">创建新账号</text>
						<text class="header-subtitle">注册后即可使用清扫任务功能</text>
					</view>
				</view>

				<view class="register-card card">
					<view class="form-field">
						<view class="field-icon">
							<image class="field-icon-img" :src="userIconPath" mode="aspectFit"></image>
						</view>
						<input
							class="field-input"
							placeholder="至少2个字符"
							placeholder-class="field-placeholder"
							:value="username"
							@input="onInput($event, 'username')"
							maxlength="50"
						/>
					</view>

					<view class="form-field">
						<view class="field-icon">
							<image class="field-icon-img" :src="lockIconPath" mode="aspectFit"></image>
						</view>
						<input
							class="field-input field-input--password"
							placeholder="至少6个字符"
							placeholder-class="field-placeholder"
							:password="!showPassword"
							:value="password"
							@input="onInput($event, 'password')"
							maxlength="50"
						/>
						<view class="field-toggle" @tap="togglePassword">
							<text class="field-toggle-text">{{ showPassword ? '隐藏' : '显示' }}</text>
						</view>
					</view>

					<view class="form-field">
						<view class="field-icon">
							<image class="field-icon-img" :src="lockIconPath" mode="aspectFit"></image>
						</view>
						<input
							class="field-input field-input--password"
							placeholder="再次输入密码"
							placeholder-class="field-placeholder"
							:password="!showConfirmPassword"
							:value="confirmPassword"
							@input="onInput($event, 'confirmPassword')"
							@confirm="handleRegister"
							maxlength="50"
						/>
						<view class="field-toggle" @tap="toggleConfirmPassword">
							<text class="field-toggle-text">{{ showConfirmPassword ? '隐藏' : '显示' }}</text>
						</view>
					</view>

					<view class="form-field form-field--optional">
						<view class="field-icon field-icon--optional">
							<image class="field-icon-img" :src="emailIconPath" mode="aspectFit"></image>
						</view>
						<input
							class="field-input"
							placeholder="邮箱（选填）"
							placeholder-class="field-placeholder"
							:value="email"
							@input="onInput($event, 'email')"
							maxlength="128"
						/>
					</view>

					<view class="form-field form-field--optional">
						<view class="field-icon field-icon--optional">
							<image class="field-icon-img" :src="phoneIconPath" mode="aspectFit"></image>
						</view>
						<input
							class="field-input"
							placeholder="手机号（选填）"
							placeholder-class="field-placeholder"
							type="number"
							:value="phone"
							@input="onInput($event, 'phone')"
							maxlength="11"
						/>
					</view>

					<button class="btn-register" :loading="loading" :disabled="loading" @tap="handleRegister">
						注 册
					</button>
				</view>

				<view class="register-footer">
					<text class="footer-text">已有账号？</text>
					<text class="footer-link" @tap="goBack">返回登录</text>
				</view>
			</view>
		</scroll-view>
	</view>
</template>

<script>
	import { post } from '@/utils/api.js'
	import {
		validateUsername,
		validatePassword,
		validateConfirmPassword,
		validateEmail,
		validatePhone,
		validateForm,
	} from '@/utils/validate.js'
	import { IMAGE } from '@/utils/constants.js'

	export default {
		data() {
			return {
				username: '',
				password: '',
				confirmPassword: '',
				email: '',
				phone: '',
				loading: false,
				showPassword: false,
				showConfirmPassword: false,
				userIconPath: IMAGE.iconUser,
				lockIconPath: IMAGE.iconLock,
				emailIconPath: IMAGE.iconEmail,
				phoneIconPath: IMAGE.iconPhone,
			}
		},
		methods: {
			onInput(e, field) {
				this[field] = e.detail.value
			},
			togglePassword() {
				this.showPassword = !this.showPassword
			},
			toggleConfirmPassword() {
				this.showConfirmPassword = !this.showConfirmPassword
			},
			async handleRegister() {
				const { username, password, confirmPassword, email, phone } = this
				const error = validateForm([
					validateUsername(username),
					validatePassword(password),
					validateConfirmPassword(password, confirmPassword),
					validateEmail(email),
					validatePhone(phone),
				])
				if (error) {
					uni.showToast({ title: error, icon: 'none' })
					return
				}

				this.loading = true
				try {
					await post('/user/register', {
						username: username.trim(),
						password,
						email: email.trim() || undefined,
						phone: phone.trim() || undefined,
					})
					uni.showToast({ title: '注册成功', icon: 'success' })
					setTimeout(() => uni.navigateBack(), 1000)
				} catch (err) {
					uni.showToast({ title: err.message || '注册失败', icon: 'none' })
				} finally {
					this.loading = false
				}
			},
			goBack() {
				uni.navigateBack()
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

	.register-page {
		position: relative;
		padding: 0 32rpx 60rpx;
		min-height: 100%;
		box-sizing: border-box;
	}

	.register-header {
		position: relative;
		padding: 48rpx 0 40rpx;
	}

	.header-bg {
		position: absolute;
		left: 50%;
		top: -60rpx;
		transform: translateX(-50%);
		width: 140%;
		height: 280rpx;
		background: radial-gradient(
			ellipse 70% 100% at 50% 0%,
			rgba(7, 193, 96, 0.12) 0%,
			rgba(7, 193, 96, 0.04) 40%,
			transparent 70%
		);
		pointer-events: none;
	}

	.header-content {
		position: relative;
	}

	.header-title {
		font-size: 42rpx;
		font-weight: 700;
		color: var(--color-text);
		display: block;
		margin-bottom: 12rpx;
		letter-spacing: 0.02em;
	}

	.header-subtitle {
		font-size: 26rpx;
		color: var(--color-text-tertiary);
		letter-spacing: 0.04em;
	}

	.register-card {
		padding: 28rpx 28rpx 32rpx;
	}

	.form-field {
		position: relative;
		display: flex;
		flex-direction: row;
		align-items: center;
		height: 92rpx;
		padding: 0 24rpx 0 20rpx;
		background: var(--color-bg-input);
		border-radius: var(--radius-md);
		border: 2rpx solid transparent;
		margin-bottom: 20rpx;
		transition: border-color 0.2s ease;
	}

	.form-field:focus-within {
		border-color: var(--color-primary);
	}

	.form-field--optional {
		margin-bottom: 20rpx;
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

	.field-icon--optional {
		background: rgba(153, 153, 153, 0.08);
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

	.btn-register {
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

	.btn-register::after {
		border: none;
	}

	.btn-register[disabled] {
		opacity: 0.5;
		box-shadow: none;
	}

	.register-footer {
		margin-top: 40rpx;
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
