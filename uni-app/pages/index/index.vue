<template>
	<view class="page-wrapper">
		<custom-navbar title="清扫任务" :back="false" color="black" background="#fff"></custom-navbar>
		<view class="page-container">
			<view class="tab-content">
				<view class="filter-bar">
					<view
						class="filter-tab"
						:class="{ 'filter-tab--active': activeTab === 'all' }"
						@tap="switchTab('all')"
					>
						<text>全部</text>
					</view>
					<view
						class="filter-tab"
						:class="{ 'filter-tab--active': activeTab === 'pending' }"
						@tap="switchTab('pending')"
					>
						<text>待处理</text>
						<view v-if="pendingCount > 0" class="filter-badge">
							{{ pendingCount > 99 ? '99+' : pendingCount }}
						</view>
					</view>
					<view
						class="filter-tab"
						:class="{ 'filter-tab--active': activeTab === 'done' }"
						@tap="switchTab('done')"
					>
						<text>已完成</text>
					</view>
				</view>

				<scroll-view
					class="task-scroll"
					scroll-y
					:refresher-enabled="true"
					:refresher-triggered="refreshing"
					@refresherrefresh="onRefresh"
					@scrolltolower="onScrollToLower"
				>
					<view v-if="loading && cameraGroups.length === 0" class="state-wrap">
						<view class="loading-spinner"></view>
						<text class="state-text">加载中...</text>
					</view>

					<view v-else-if="!loading && cameraGroups.length === 0" class="state-wrap state-wrap--empty">
						<image class="empty-icon" :src="emptyIconPath" mode="aspectFit"></image>
						<text class="state-text state-text--main">暂无清扫任务</text>
						<text class="state-text state-text--sub">下拉刷新试试</text>
					</view>

					<view v-else class="task-list">
						<view
							v-for="group in cameraGroups"
							:key="group.cameraId"
							class="task-card fade-in"
							@tap="goTaskDetail(group)"
						>
							<view class="task-card__header">
								<view class="task-card__info">
									<text class="task-card__name">{{ group.cameraName }}</text>
									<text v-if="group.location" class="task-card__location">{{ group.location }}</text>
								</view>
								<view class="task-card__meta">
									<view v-if="group.pendingCount > 0" class="task-card__badge task-card__badge--pending">
										{{ group.pendingCount }} 条待处理
									</view>
									<view v-else-if="group.tasks.length > 0" class="task-card__badge task-card__badge--done">
										已完成
									</view>
									<text class="task-card__count">共 {{ group.tasks.length }} 条</text>
								</view>
							</view>

							<view class="task-card__body">
								<image
									v-if="group.latestTask.imageUrl"
									class="task-card__image"
									:src="group.latestTask.imageUrl"
									mode="aspectFill"
									:lazy-load="true"
								/>
								<view class="task-card__detail">
									<view class="task-card__latest">
										<text class="task-card__label">最新检测</text>
										<text class="task-card__result">{{ group.latestTask.resultText }}</text>
									</view>
									<text class="task-card__time">{{ group.latestTask.relativeTime || group.latestTask.timeText }}</text>
								</view>
								<view class="task-card__arrow">
									<image class="arrow-img" src="/static/images/icon-back.svg" mode="aspectFit" style="transform: rotate(180deg);"></image>
								</view>
							</view>
						</view>

						<view v-if="loadingMore" class="load-more">
							<view class="loading-spinner loading-spinner--small"></view>
							<text class="load-more-text">加载更多...</text>
						</view>
						<view v-else-if="!hasMore && cameraGroups.length > 0" class="load-more">
							<text class="load-more-text">没有更多了</text>
						</view>
					</view>
				</scroll-view>
			</view>

			<tab-bar active="index"></tab-bar>
		</view>
	</view>
</template>

<script>
	import { get } from '@/utils/api.js'
	import config from '@/utils/config.js'
	import { parseDetectionResult } from '@/utils/detection-format.js'
	import { formatTime, formatRelativeTime } from '@/utils/format.js'
	import { IMAGE, PAGE_SIZE } from '@/utils/constants.js'
	import { isLoggedIn } from '@/utils/auth.js'

	export default {
		data() {
			return {
				cameraGroups: [],
				loading: false,
				refreshing: false,
				activeTab: 'all',
				currentPage: 1,
				pageSize: PAGE_SIZE,
				total: 0,
				hasMore: true,
				loadingMore: false,
				pendingCount: 0,
				emptyIconPath: IMAGE.iconEmpty,
			}
		},
		_timer: null,
		_lastPendingCount: 0,
		onLoad() {
			if (!isLoggedIn()) {
				uni.reLaunch({ url: '/pages/login/login' })
				return
			}
			this.loadTasks()
		},
		onShow() {
			this.loadTasks()
			this.startPolling()
		},
		onHide() {
			this.stopPolling()
		},
		onUnload() {
			this.stopPolling()
		},
		methods: {
			startPolling() {
				this.stopPolling()
				this._timer = setInterval(() => {
					this.checkNewTasks()
				}, config.refreshInterval)
			},
			stopPolling() {
				if (this._timer) {
					clearInterval(this._timer)
					this._timer = null
				}
			},
			async checkNewTasks() {
				try {
					const res = await get('/detection/record/page', {
						current: 1,
						size: 1,
						processed: 0,
						notifiedOnly: true,
					})
					const newPending = res.data.total || 0
					if (this._lastPendingCount > 0 && newPending > this._lastPendingCount) {
						const diff = newPending - this._lastPendingCount
						uni.showToast({ title: `收到${diff}条新任务`, icon: 'none' })
						this.loadTasks()
					}
					this._lastPendingCount = newPending
				} catch (e) { /* ignore */ }
			},
			switchTab(tab) {
				if (tab === this.activeTab) return
				this.activeTab = tab
				this.cameraGroups = []
				this.currentPage = 1
				this.hasMore = true
				this.loadTasks()
			},
			async loadTasks() {
				if (this.loading) return
				this.loading = true
				this.currentPage = 1
				this.hasMore = true
				try {
					const params = { current: 1, size: this.pageSize, notifiedOnly: true }
					if (this.activeTab === 'pending') {
						params.processed = 0
					}
					const res = await get('/detection/record/page', params)
					const tasks = (res.data.records || []).map(r => this.formatTask(r))

					let cameraGroups
					if (this.activeTab === 'done') {
						const allRes = await get('/detection/record/page', {
							current: 1,
							size: 100,
							notifiedOnly: true,
						})
						const allTasks = (allRes.data.records || []).map(r => this.formatTask(r))
						const grouped = this.groupByCamera(allTasks)
						cameraGroups = grouped.filter(g => g.pendingCount === 0)
					} else {
						cameraGroups = this.groupByCamera(tasks)
					}

					const pendingCount = this.flattenGroups().filter(t => t.processed === 0).length

					this._lastPendingCount = pendingCount
					this.cameraGroups = cameraGroups
					this.total = res.data.total || 0
					this.hasMore = tasks.length < (res.data.total || 0)
					this.pendingCount = pendingCount
				} catch (err) {
					uni.showToast({ title: err.message || '加载失败', icon: 'none' })
				} finally {
					this.loading = false
					this.refreshing = false
				}
			},
			async loadMore() {
				if (this.loadingMore || !this.hasMore) return
				this.loadingMore = true
				const nextPage = this.currentPage + 1
				try {
					const params = { current: nextPage, size: this.pageSize, notifiedOnly: true }
					if (this.activeTab === 'pending') params.processed = 0
					if (this.activeTab === 'done') params.processed = 1
					const res = await get('/detection/record/page', params)
					const newTasks = (res.data.records || []).map(r => this.formatTask(r))
					const allTasks = this.flattenGroups().concat(newTasks)
					const cameraGroups = this.groupByCamera(allTasks)

					this.cameraGroups = cameraGroups
					this.currentPage = nextPage
					this.hasMore = allTasks.length < (res.data.total || 0)
				} catch (err) {
					uni.showToast({ title: err.message || '加载失败', icon: 'none' })
				} finally {
					this.loadingMore = false
				}
			},
			flattenGroups() {
				const tasks = []
				this.cameraGroups.forEach(g => {
					tasks.push(...g.tasks)
				})
				return tasks
			},
			groupByCamera(tasks) {
				const groupMap = new Map()

				tasks.forEach(task => {
					const cameraId = task.cameraId || 0
					const cameraName = task.cameraName || '未知设备'
					const key = `${cameraId}_${cameraName}`

					if (!groupMap.has(key)) {
						groupMap.set(key, {
							cameraId,
							cameraName,
							location: task.cameraLocation || '',
							tasks: [],
							pendingCount: 0,
							latestTime: task.detectionTime,
							latestTask: task,
							firstPendingId: null,
						})
					}

					const group = groupMap.get(key)
					group.tasks.push(task)

					if (task.processed === 0) {
						group.pendingCount++
						if (!group.firstPendingId) {
							group.firstPendingId = task.id
						}
					}

					if (new Date(task.detectionTime) > new Date(group.latestTime)) {
						group.latestTime = task.detectionTime
						group.latestTask = task
					}
				})

				return Array.from(groupMap.values()).sort((a, b) => {
					if (a.pendingCount !== b.pendingCount) {
						return b.pendingCount - a.pendingCount
					}
					return new Date(b.latestTime) - new Date(a.latestTime)
				})
			},
			formatTask(record) {
				const parsed = parseDetectionResult(record.detectionResult)
				const imageUrl = this.getImageUrl(record.imageUrl)
				return {
					...record,
					imageUrl,
					resultText: parsed.summaryText,
					timeText: formatTime(record.detectionTime),
					relativeTime: formatRelativeTime(record.detectionTime),
					statusText: record.processed === 1 ? '已处理' : '待处理',
				}
			},
			getImageUrl(path) {
				if (!path) return ''
				if (path.startsWith('http')) return path
				return config.baseUrl + path
			},
			onRefresh() {
				this.refreshing = true
				this.loadTasks()
			},
			goTaskDetail(group) {
				uni.navigateTo({
					url: `/pages/task-detail/task-detail?cameraId=${group.cameraId}&cameraName=${encodeURIComponent(group.cameraName)}&location=${encodeURIComponent(group.location)}`,
				})
			},
			onScrollToLower() {
				this.loadMore()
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

	.filter-bar {
		display: flex;
		flex-direction: row;
		background-color: #fff;
		padding: 16rpx 32rpx 20rpx;
		gap: 16rpx;
		flex-shrink: 0;
	}

	.filter-tab {
		position: relative;
		padding: 14rpx 36rpx;
		border-radius: var(--radius-full);
		font-size: 26rpx;
		color: var(--color-text-secondary);
		background-color: var(--color-bg-input);
		display: flex;
		align-items: center;
		transition: all 0.2s ease;
	}

	.filter-tab--active {
		background-color: var(--color-primary-light);
		color: var(--color-primary);
		font-weight: 600;
	}

	.filter-badge {
		position: absolute;
		top: -8rpx;
		right: -8rpx;
		background: linear-gradient(135deg, var(--color-danger) 0%, #e54d42 100%);
		color: #fff;
		font-size: 20rpx;
		min-width: 32rpx;
		height: 32rpx;
		border-radius: 16rpx;
		display: flex;
		align-items: center;
		justify-content: center;
		padding: 0 8rpx;
		font-weight: 500;
	}

	.task-scroll {
		flex: 1;
		min-height: 0;
	}

	.state-wrap {
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		padding: 120rpx 0;
		gap: 16rpx;
	}

	.state-wrap--empty {
		padding: 160rpx 0;
	}

	.state-text {
		font-size: 26rpx;
		color: var(--color-text-tertiary);
	}

	.state-text--main {
		font-size: 30rpx;
		color: var(--color-text-secondary);
		margin-top: 8rpx;
	}

	.state-text--sub {
		font-size: 24rpx;
		color: var(--color-text-placeholder);
	}

	.empty-icon {
		width: 80rpx;
		height: 100rpx;
		margin-bottom: 8rpx;
	}

	.task-list {
		padding: 24rpx 24rpx 16rpx;
	}

	.task-card {
		background: var(--color-bg-card);
		border-radius: var(--radius-xl);
		padding: 28rpx;
		margin-bottom: 20rpx;
		box-shadow: 0 4rpx 20rpx var(--color-shadow);
		border: 1rpx solid rgba(0, 0, 0, 0.03);
		border-left: 6rpx solid var(--color-primary);
		transition: transform 0.15s ease, box-shadow 0.15s ease;
	}

	.task-card:active {
		transform: scale(0.985);
		box-shadow: 0 2rpx 12rpx var(--color-shadow);
	}

	.task-card__header {
		display: flex;
		justify-content: space-between;
		align-items: flex-start;
		margin-bottom: 20rpx;
		gap: 16rpx;
	}

	.task-card__info {
		flex: 1;
		overflow: hidden;
		min-width: 0;
	}

	.task-card__name {
		display: block;
		font-size: 30rpx;
		font-weight: 600;
		color: var(--color-text);
		margin-bottom: 6rpx;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}

	.task-card__location {
		display: block;
		font-size: 24rpx;
		color: var(--color-text-tertiary);
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}

	.task-card__meta {
		display: flex;
		flex-direction: column;
		align-items: flex-end;
		gap: 8rpx;
		flex-shrink: 0;
	}

	.task-card__badge {
		padding: 6rpx 16rpx;
		border-radius: var(--radius-full);
		font-size: 22rpx;
		font-weight: 500;
		white-space: nowrap;
		line-height: 1.4;
	}

	.task-card__badge--pending {
		background: linear-gradient(135deg, var(--color-danger) 0%, #e54d42 100%);
		color: #fff;
	}

	.task-card__badge--done {
		background-color: var(--color-primary-light);
		color: var(--color-primary);
	}

	.task-card__count {
		font-size: 24rpx;
		color: var(--color-text-tertiary);
		white-space: nowrap;
	}

	.task-card__body {
		display: flex;
		gap: 16rpx;
		align-items: center;
	}

	.task-card__image {
		width: 140rpx;
		height: 105rpx;
		border-radius: var(--radius-md);
		background-color: var(--color-bg-input);
		flex-shrink: 0;
	}

	.task-card__detail {
		flex: 1;
		overflow: hidden;
		min-width: 0;
	}

	.task-card__latest {
		display: flex;
		align-items: center;
		gap: 8rpx;
		margin-bottom: 8rpx;
	}

	.task-card__label {
		font-size: 24rpx;
		color: var(--color-text-tertiary);
		flex-shrink: 0;
	}

	.task-card__result {
		font-size: 28rpx;
		color: var(--color-text);
		font-weight: 500;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}

	.task-card__time {
		display: block;
		font-size: 24rpx;
		color: var(--color-text-tertiary);
	}

	.task-card__arrow {
		width: 24rpx;
		height: 24rpx;
		flex-shrink: 0;
		display: flex;
		align-items: center;
		justify-content: center;
		opacity: 0.4;
	}

	.arrow-img {
		width: 12px;
		height: 24rpx;
	}

	.load-more {
		display: flex;
		align-items: center;
		justify-content: center;
		padding: 32rpx 0;
		gap: 12rpx;
	}

	.load-more-text {
		font-size: 26rpx;
		color: var(--color-text-tertiary);
	}
</style>
