<script>
	import { getToken, getUserInfo, isLoggedIn, setLoginInfo, logout as authLogout } from './utils/auth.js'

	export default {
		globalData: {
			userInfo: null,
			token: null,
		},

		onLaunch() {
			this._restoreLoginState()
		},

		methods: {
			_restoreLoginState() {
				const token = getToken()
				const userInfo = getUserInfo()
				if (token && userInfo) {
					this.globalData.token = token
					this.globalData.userInfo = userInfo
				}
			},

			checkLogin() {
				return isLoggedIn()
			},

			setLoginInfo(token, userInfo) {
				this.globalData.token = token
				this.globalData.userInfo = userInfo
				setLoginInfo(token, userInfo)
			},

			logout() {
				this.globalData.token = null
				this.globalData.userInfo = null
				authLogout()
			},
		},
	}
</script>

<style>
	page {
		--color-primary: #07c160;
		--color-primary-light: rgba(7, 193, 96, 0.1);
		--color-primary-dark: #06ad56;
		--color-primary-soft: rgba(7, 193, 96, 0.06);
		--color-danger: #fa5151;
		--color-danger-light: rgba(250, 81, 81, 0.08);
		--color-warning: #ffc300;
		--color-success: #07c160;
		--color-info: #1989fa;
		--color-bg: #f5f6f8;
		--color-bg-card: #ffffff;
		--color-bg-input: #f7f8fa;
		--color-text: #1a1a1a;
		--color-text-secondary: #666666;
		--color-text-tertiary: #999999;
		--color-text-placeholder: #bbbbbb;
		--color-border: #eeeeee;
		--color-border-light: #f5f5f5;
		--color-shadow: rgba(0, 0, 0, 0.05);

		--radius-sm: 12rpx;
		--radius-md: 16rpx;
		--radius-lg: 20rpx;
		--radius-xl: 24rpx;
		--radius-full: 999rpx;

		--spacing-xs: 8rpx;
		--spacing-sm: 16rpx;
		--spacing-md: 24rpx;
		--spacing-lg: 32rpx;
		--spacing-xl: 48rpx;

		height: 100vh;
		font-family: -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, 'PingFang SC', 'Microsoft YaHei', Arial, sans-serif;
		font-size: 28rpx;
		color: var(--color-text);
		background-color: var(--color-bg);
		box-sizing: border-box;
		-webkit-font-smoothing: antialiased;
	}

	view, text, scroll-view {
		box-sizing: border-box;
	}

	.container {
		height: 100%;
		display: flex;
		flex-direction: column;
	}

	.btn-primary {
		background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-primary-dark) 100%);
		color: #fff;
		border: none;
		border-radius: var(--radius-lg);
		padding: 28rpx 0;
		font-size: 32rpx;
		font-weight: 600;
		text-align: center;
		line-height: 1;
		letter-spacing: 0.04em;
		box-shadow: 0 8rpx 24rpx rgba(7, 193, 96, 0.3);
		transition: opacity 0.2s ease;
	}

	.btn-primary::after {
		border: none;
	}

	.btn-primary:active {
		opacity: 0.85;
	}

	.btn-primary[disabled] {
		opacity: 0.5;
		box-shadow: none;
	}

	.btn-secondary {
		background-color: transparent;
		color: var(--color-primary);
		border: 2rpx solid var(--color-primary);
		border-radius: var(--radius-lg);
		padding: 26rpx 0;
		font-size: 30rpx;
		font-weight: 500;
		text-align: center;
		line-height: 1;
	}

	.btn-secondary::after {
		border: none;
	}

	.btn-secondary[disabled] {
		opacity: 0.5;
	}

	.btn-danger {
		background: linear-gradient(135deg, var(--color-danger) 0%, #e54d42 100%);
		color: #fff;
		border: none;
		border-radius: var(--radius-lg);
		padding: 28rpx 0;
		font-size: 32rpx;
		font-weight: 500;
		text-align: center;
		line-height: 1;
		box-shadow: 0 8rpx 24rpx rgba(250, 81, 81, 0.25);
	}

	.btn-danger::after {
		border: none;
	}

	.btn-danger:active {
		opacity: 0.85;
	}

	.input-field {
		background-color: var(--color-bg-input);
		border: 2rpx solid var(--color-border);
		border-radius: var(--radius-md);
		padding: 24rpx 28rpx;
		font-size: 30rpx;
		color: var(--color-text);
		width: 100%;
		transition: border-color 0.2s ease;
	}

	.card {
		background: var(--color-bg-card);
		border-radius: var(--radius-xl);
		padding: 28rpx;
		box-shadow: 0 4rpx 20rpx var(--color-shadow);
		border: 1rpx solid rgba(0, 0, 0, 0.03);
	}

	.section-title-row {
		display: flex;
		align-items: center;
		gap: 12rpx;
		margin-bottom: 16rpx;
	}

	.section-bar {
		width: 6rpx;
		height: 28rpx;
		border-radius: 3rpx;
		background: linear-gradient(180deg, var(--color-primary) 0%, var(--color-primary-dark) 100%);
	}

	.section-title-text {
		font-size: 30rpx;
		font-weight: 600;
		color: var(--color-text);
		flex: 1;
	}

	.loading-spinner {
		width: 48rpx;
		height: 48rpx;
		border: 4rpx solid #e8e8e8;
		border-top-color: var(--color-primary);
		border-radius: 50%;
		animation: spin 0.75s linear infinite;
	}

	.loading-spinner--small {
		width: 32rpx;
		height: 32rpx;
		border-width: 3rpx;
	}

	@keyframes spin {
		to { transform: rotate(360deg); }
	}

	@keyframes fadeIn {
		from { opacity: 0; transform: translateY(8rpx); }
		to { opacity: 1; transform: translateY(0); }
	}

	@keyframes pulse {
		0%, 100% { opacity: 1; transform: scale(1); }
		50% { opacity: 0.6; transform: scale(1.15); }
	}

	.fade-in {
		animation: fadeIn 0.3s ease-out;
	}
</style>
