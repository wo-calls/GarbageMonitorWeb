<template>
	<view class="nav-bar" :class="extClass">
		<view
			class="nav-bar__inner"
			:class="[ios ? 'nav-bar--ios' : 'nav-bar--android']"
			:style="{
				color: color,
				background: background,
				...displayStyleObj,
				paddingRight: innerPaddingRight,
				...safeAreaTopObj,
			}"
		>
			<view class="nav-bar__left" :style="{ width: leftWidth }">
				<template v-if="back || homeButton">
					<view v-if="back" class="nav-bar__btn" hover-class="nav-bar__btn--active" :hover-stay-time="100" @tap="goBack">
						<image class="nav-bar__back-icon" :src="backIconPath" mode="aspectFit"></image>
					</view>
					<view v-if="homeButton" class="nav-bar__btn" hover-class="nav-bar__btn--active" :hover-stay-time="100" @tap="goHome">
						<image class="nav-bar__home-icon" src="/static/images/icon-back.svg" mode="aspectFit"></image>
					</view>
				</template>
				<slot v-else name="left"></slot>
			</view>

			<view class="nav-bar__center">
				<view v-if="loading" class="nav-bar__loading">
					<view class="nav-bar__loading-icon"></view>
				</view>
				<text v-else class="nav-bar__title">{{ title }}</text>
				<slot name="center"></slot>
			</view>

			<view class="nav-bar__right">
				<slot name="right"></slot>
			</view>
		</view>
	</view>
</template>

<script>
	export default {
		name: 'CustomNavbar',
		props: {
			extClass: { type: String, default: '' },
			title: { type: String, default: '' },
			background: { type: String, default: '#ffffff' },
			color: { type: String, default: '#1a1a1a' },
			back: { type: Boolean, default: true },
			loading: { type: Boolean, default: false },
			homeButton: { type: Boolean, default: false },
			animated: { type: Boolean, default: true },
			show: { type: Boolean, default: true },
			delta: { type: Number, default: 1 },
		},
		data() {
			return {
				backIconPath: '/static/images/icon-back.svg',
				ios: true,
				innerPaddingRight: '',
				leftWidth: '',
				safeAreaTopObj: {},
				displayStyleObj: {},
			}
		},
		watch: {
			show: {
				handler(val) {
					this.updateDisplayStyle(val)
				},
				immediate: true,
			},
		},
		mounted() {
			this.initNavBar()
		},
		methods: {
			initNavBar() {
				try {
					const sysInfo = uni.getSystemInfoSync()
					const platform = sysInfo.platform
					const isAndroid = platform === 'android'
					const isDevtools = platform === 'devtools'
					const windowWidth = sysInfo.windowWidth
					const safeArea = sysInfo.safeArea || { top: 0 }
					const top = safeArea.top || 0

					// #ifdef MP-WEIXIN
					const rect = uni.getMenuButtonBoundingClientRect()
					this.innerPaddingRight = `padding-right: ${windowWidth - rect.left}px`
					this.leftWidth = `${windowWidth - rect.left}px`
					// #endif

					// #ifndef MP-WEIXIN
					this.innerPaddingRight = ''
					this.leftWidth = '100px'
					// #endif

					this.ios = !isAndroid

					if (isDevtools || isAndroid) {
						this.safeAreaTopObj = {
							height: `calc(var(--nav-height, 44px) + ${top}px)`,
							paddingTop: `${top}px`,
						}
					}
				} catch (e) {
					this.ios = true
					this.innerPaddingRight = ''
					this.leftWidth = '100px'
					this.safeAreaTopObj = {}
				}
			},
			updateDisplayStyle(show) {
				if (this.animated) {
					this.displayStyleObj = {
						opacity: show ? '1' : '0',
						transition: 'opacity 0.5s',
					}
				} else {
					this.displayStyleObj = {
						display: show ? '' : 'none',
					}
				}
			},
			goBack() {
				if (this.delta) {
					uni.navigateBack({ delta: this.delta })
				}
				this.$emit('back', { delta: this.delta })
			},
			goHome() {
				this.$emit('home', {})
			},
		},
	}
</script>

<style>
	.nav-bar {
		--nav-height: 44px;
		--nav-left-gap: 16px;
		overflow: hidden;
		color: var(--color-text);
		flex: none;
	}

	.nav-bar--android {
		--nav-height: 48px;
	}

	.nav-bar__inner {
		position: relative;
		top: 0;
		left: 0;
		height: calc(var(--nav-height, 44px) + var(--status-bar-height, 0px));
		display: flex;
		flex-direction: row;
		align-items: center;
		justify-content: space-between;
		padding-top: var(--status-bar-height, 0px);
		width: 100%;
		box-sizing: border-box;
		box-shadow: 0 2rpx 16rpx rgba(0, 0, 0, 0.04);
		border-bottom: 1rpx solid var(--color-border-light);
	}

	.nav-bar__left {
		position: relative;
		padding-left: var(--nav-left-gap);
		display: flex;
		flex-direction: row;
		align-items: center;
		height: 100%;
		box-sizing: border-box;
		width: 100px;
		flex-shrink: 0;
	}

	.nav-bar__btn {
		display: flex;
		align-items: center;
		justify-content: center;
		padding: 11px 18px 11px 16px;
		margin: -11px -18px -11px -16px;
		border-radius: 8rpx;
	}

	.nav-bar__btn--active {
		opacity: 0.5;
	}

	.nav-bar__back-icon {
		width: 12px;
		height: 24px;
	}

	.nav-bar__home-icon {
		width: 24px;
		height: 24px;
	}

	.nav-bar__center {
		font-size: 17px;
		text-align: center;
		position: relative;
		display: flex;
		flex-direction: row;
		align-items: center;
		justify-content: center;
		font-weight: 600;
		flex: 1;
		height: 100%;
		position: absolute;
		left: 0;
		right: 0;
		top: var(--status-bar-height, 0px);
		bottom: 0;
		pointer-events: none;
	}

	.nav-bar__center > * {
		pointer-events: auto;
	}

	.nav-bar__title {
		max-width: 420rpx;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
		letter-spacing: 0.5rpx;
		color: var(--color-text);
	}

	.nav-bar__loading {
		margin-right: 4px;
		display: flex;
		align-items: center;
	}

	.nav-bar__loading-icon {
		font-size: 16px;
		width: 16px;
		height: 16px;
		display: block;
		border: 2px solid #606060;
		border-top-color: transparent;
		border-radius: 50%;
		animation: nav-loading 1s linear infinite;
	}

	@keyframes nav-loading {
		from { transform: rotate(0); }
		to { transform: rotate(360deg); }
	}

	.nav-bar__right {
		display: flex;
		align-items: center;
		width: 100px;
		flex-shrink: 0;
		justify-content: flex-end;
		padding-right: var(--nav-left-gap);
		box-sizing: border-box;
	}
</style>
