<template>
	<view class="tab-bar">
		<view
			class="tab-bar__item"
			:class="{ 'tab-bar__item--active': active === 'index' }"
			hover-class="tab-bar__item--pressed"
			:hover-stay-time="80"
			@tap="switchTab('index')"
		>
			<view class="tab-bar__indicator"></view>
			<view class="tab-bar__content">
				<view class="tab-bar__icon">
					<image
						class="tab-bar__icon-img"
						:src="active === 'index' ? taskIconActive : taskIcon"
						mode="aspectFit"
					></image>
				</view>
				<text class="tab-bar__label">任务</text>
			</view>
		</view>
		<view
			class="tab-bar__item"
			:class="{ 'tab-bar__item--active': active === 'profile' }"
			hover-class="tab-bar__item--pressed"
			:hover-stay-time="80"
			@tap="switchTab('profile')"
		>
			<view class="tab-bar__indicator"></view>
			<view class="tab-bar__content">
				<view class="tab-bar__icon">
					<image
						class="tab-bar__icon-img"
						:src="active === 'profile' ? profileIconActive : profileIcon"
						mode="aspectFit"
					></image>
				</view>
				<text class="tab-bar__label">我的</text>
			</view>
		</view>
	</view>
</template>

<script>
	import { IMAGE } from '@/utils/constants.js'

	export default {
		name: 'TabBar',
		props: {
			active: {
				type: String,
				default: 'index',
			},
		},
		data() {
			return {
				taskIcon: IMAGE.iconTask,
				taskIconActive: IMAGE.iconTaskActive,
				profileIcon: IMAGE.iconProfile,
				profileIconActive: IMAGE.iconProfileActive,
			}
		},
		methods: {
			switchTab(page) {
				if (page === this.active) return
				const url = page === 'index' ? '/pages/index/index' : '/pages/profile/profile'
				uni.reLaunch({ url })
			},
		},
	}
</script>

<style>
	.tab-bar {
		display: flex;
		flex-direction: row;
		align-items: stretch;
		min-height: 112rpx;
		padding-bottom: env(safe-area-inset-bottom);
		background: var(--color-bg-card);
		border-top: 1rpx solid var(--color-border-light);
		flex-shrink: 0;
		box-shadow: 0 -4rpx 24rpx rgba(0, 0, 0, 0.03);
	}

	.tab-bar__item {
		flex: 1;
		position: relative;
		display: flex;
		align-items: center;
		justify-content: center;
		padding: 10rpx 0 6rpx;
	}

	.tab-bar__indicator {
		position: absolute;
		top: 0;
		left: 50%;
		transform: translateX(-50%);
		width: 48rpx;
		height: 6rpx;
		border-radius: 3rpx;
		background: transparent;
		transition: background 0.25s ease;
	}

	.tab-bar__item--active .tab-bar__indicator {
		background: var(--color-primary);
	}

	.tab-bar__item--pressed {
		opacity: 0.92;
	}

	.tab-bar__content {
		position: relative;
		z-index: 1;
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		gap: 6rpx;
	}

	.tab-bar__icon {
		width: 52rpx;
		height: 52rpx;
		display: flex;
		align-items: center;
		justify-content: center;
		transition: transform 0.2s ease;
	}

	.tab-bar__item--active .tab-bar__icon {
		transform: scale(1.08);
	}

	.tab-bar__icon-img {
		width: 44rpx;
		height: 44rpx;
	}

	.tab-bar__label {
		font-size: 22rpx;
		color: var(--color-text-tertiary);
		font-weight: 400;
		line-height: 1.2;
		transition: color 0.2s ease;
	}

	.tab-bar__item--active .tab-bar__label {
		color: var(--color-primary);
		font-weight: 600;
	}
</style>
