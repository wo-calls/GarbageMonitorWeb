<template>
	<view class="page-wrapper">
		<custom-navbar :title="cameraName || '任务详情'" :back="true" color="black" background="#f5f6f8"></custom-navbar>

		<scroll-view class="scroll-container" scroll-y :style="{ height: scrollHeight }" :refresher-enabled="true" :refresher-triggered="refreshing" @refresherrefresh="onRefresh">
			<view class="page-content">

				<view v-if="loading" class="state-wrap">
					<view class="loading-spinner"></view>
					<text class="state-text">加载中...</text>
				</view>

				<template v-else-if="tasks.length > 0">

					<!-- 统计卡片 -->
					<view class="stats-card card">
						<view class="stats-header">
							<text class="stats-title">{{ cameraName }}</text>
							<text v-if="location" class="stats-location">{{ location }}</text>
						</view>
						<view class="stats-row">
							<view class="stats-item">
								<text class="stats-num">{{ tasks.length }}</text>
								<text class="stats-label">总任务</text>
							</view>
							<view class="stats-divider"></view>
							<view class="stats-item stats-item--pending">
								<text class="stats-num stats-num--pending">{{ pendingCount }}</text>
								<text class="stats-label">待处理</text>
							</view>
							<view class="stats-divider"></view>
							<view class="stats-item stats-item--done">
								<text class="stats-num stats-num--done">{{ tasks.length - pendingCount }}</text>
								<text class="stats-label">已完成</text>
							</view>
						</view>
					</view>

					<!-- 检测记录 -->
					<view class="section">
						<view class="section-header">
							<view class="section-title-row">
								<view class="section-bar"></view>
								<text class="section-title-text">检测记录</text>
							</view>
							<text class="section-count">{{ displayTasks.length }}/{{ tasks.length }}</text>
						</view>

						<view class="task-list">
							<view
								v-for="item in displayTasks"
								:key="item.id"
								class="task-item"
								:class="{
									'task-item--done': item.processed === 1,
									'task-item--pending': item.processed === 0,
									'task-item--selected': selectedTaskId === item.id,
								}"
								@tap="selectTask(item.id)"
							>
								<view class="task-item__header">
									<view class="task-item__status">
										<view class="status-dot" :class="item.processed === 1 ? 'status-dot--done' : 'status-dot--pending'"></view>
										<text class="status-text" :class="item.processed === 1 ? 'status-text--done' : 'status-text--pending'">{{ item.statusText }}</text>
									</view>
									<text class="task-item__time">{{ item.timeText }}</text>
								</view>

								<view class="task-item__body">
									<image
										v-if="item.imageUrl"
										class="task-item__image"
										:src="item.imageUrl"
										mode="aspectFill"
										:lazy-load="true"
										@tap.stop="previewImage(item.imageUrl)"
									/>
									<view class="task-item__info">
										<text class="task-item__result">{{ item.resultText }}</text>
										<view v-if="item.categoryStats && item.categoryStats.length > 0" class="task-item__tags">
											<text
												v-for="stat in item.categoryStats"
												:key="stat.name"
												class="tag"
												:class="'tag--' + stat.key"
											>{{ stat.name }} ×{{ stat.count }}</text>
										</view>
									</view>
								</view>
							</view>
						</view>

						<view v-if="pendingCount > 3" class="expand-section">
							<view class="expand-btn" @tap="toggleShowAll">
								<text>{{ showAllTasks ? '收起' : '展开全部 ' + pendingCount + ' 条待处理' }}</text>
								<image
									class="expand-arrow"
									src="/static/images/icon-back.svg"
									mode="aspectFit"
									:style="{ transform: showAllTasks ? 'rotate(90deg)' : 'rotate(-90deg)' }"
								></image>
							</view>
						</view>
					</view>

					<!-- 操作区域 -->
					<view v-if="pendingCount > 0" class="action-section">
						<view class="section-title-row">
							<view class="section-bar"></view>
							<text class="section-title-text">上传清扫结果</text>
						</view>

						<view class="action-card card">
							<view v-if="selectedTaskId" class="selected-hint">
								<text class="hint-main">已选择任务 #{{ selectedTaskId }}</text>
								<text class="hint-sub">点击其他待处理任务可切换</text>
							</view>

							<view class="form-group">
								<text class="form-label">拍照上传</text>
								<view v-if="!processImage" class="upload-box" @tap="chooseImage">
									<view class="upload-icon-wrap">
										<image class="upload-icon" src="/static/images/icon-add.svg" mode="aspectFit"></image>
									</view>
									<text class="upload-text">点击拍照或选择图片</text>
								</view>
								<view v-else class="preview-box">
									<image class="preview-img" :src="processImage" mode="aspectFill" />
									<view class="preview-delete" @tap="removeImage">
										<text class="preview-delete__text">×</text>
									</view>
								</view>
							</view>

							<view class="form-group">
								<text class="form-label">清扫说明</text>
								<textarea
									class="form-textarea"
									placeholder="请描述清扫情况（选填）"
									:value="processContent"
									@input="onInputContent"
									maxlength="500"
								/>
							</view>

							<view class="btn-group">
								<button class="btn-primary" :loading="submitting" :disabled="submitting" @tap="submitProcess">
									完成当前任务
								</button>
								<button v-if="pendingCount > 1" class="btn-secondary" :loading="submitting" :disabled="submitting" @tap="processAll">
									批量完成 ({{ pendingCount }}条)
								</button>
							</view>
						</view>
					</view>

					<view v-else class="done-section">
						<view class="done-icon-wrap">
							<text class="done-icon">✓</text>
						</view>
						<text class="done-text">该摄像头所有任务已完成</text>
					</view>

				</template>

				<view v-else class="state-wrap state-wrap--empty">
					<image class="empty-icon" :src="emptyIconPath" mode="aspectFit"></image>
					<text class="state-text state-text--main">暂无检测记录</text>
				</view>

			</view>
		</scroll-view>
	</view>
</template>

<script>
	import { get, put } from '@/utils/api.js'
	import { parseDetectionResult } from '@/utils/detection-format.js'
	import { IMAGE } from '@/utils/constants.js'
	import config from '@/utils/config.js'

	export default {
		data() {
			return {
				cameraId: null,
				cameraName: '',
				location: '',
				tasks: [],
				displayTasks: [],
				showAllTasks: false,
				loading: true,
				refreshing: false,
				scrollHeight: '100%',
				processContent: '',
				processImage: '',
				processImageBase64: '',
				submitting: false,
				selectedTaskId: null,
				pendingCount: 0,
				emptyIconPath: IMAGE.iconEmpty,
			}
		},
		onLoad(options) {
			const cameraId = options.cameraId
			if (!cameraId) {
				uni.showToast({ title: '参数错误', icon: 'none' })
				setTimeout(() => uni.navigateBack(), 1000)
				return
			}
			this.cameraId = parseInt(cameraId)
			this.cameraName = decodeURIComponent(options.cameraName || '')
			this.location = decodeURIComponent(options.location || '')
			this.loadTasks()
		},
		onReady() {
			this.calcScrollHeight()
		},
		methods: {
			calcScrollHeight() {
				const sysInfo = uni.getSystemInfoSync()
				const windowHeight = sysInfo.windowHeight
				const statusBarHeight = sysInfo.statusBarHeight || 0
				const navHeight = sysInfo.platform === 'android' ? 48 : 44
				const totalNavHeight = statusBarHeight + navHeight
				this.scrollHeight = (windowHeight - totalNavHeight) + 'px'
			},
			async loadTasks() {
				this.loading = true
				try {
					const res = await get('/detection/record/page', {
						current: 1,
						size: 100,
						cameraId: this.cameraId,
						notifiedOnly: true,
					})
					const tasks = (res.data.records || []).map(r => this.formatTask(r))
					const pendingCount = tasks.filter(t => t.processed === 0).length

					let displayTasks
					if (pendingCount > 0) {
						displayTasks = tasks.filter(t => t.processed === 0).slice(0, 3)
					} else {
						displayTasks = tasks.slice(0, 3)
					}

					this.tasks = tasks
					this.displayTasks = displayTasks
					this.pendingCount = pendingCount
					this.loading = false
					this.showAllTasks = false
				} catch (err) {
					uni.showToast({ title: err.message || '加载失败', icon: 'none' })
					this.loading = false
				}
			},
			toggleShowAll() {
				const { showAllTasks, tasks, pendingCount } = this
				if (showAllTasks) {
					if (pendingCount > 0) {
						this.displayTasks = tasks.filter(t => t.processed === 0).slice(0, 3)
					} else {
						this.displayTasks = tasks.slice(0, 3)
					}
				} else {
					if (pendingCount > 0) {
						this.displayTasks = tasks.filter(t => t.processed === 0)
					} else {
						this.displayTasks = tasks
					}
				}
				this.showAllTasks = !showAllTasks
			},
			formatTask(record) {
				const parsed = parseDetectionResult(record.detectionResult)
				const resultText = parsed.summaryText
				const imageUrl = this.getImageUrl(record.imageUrl)
				return {
					...record,
					imageUrl,
					resultText,
					timeText: this.formatTime(record.detectionTime),
					statusText: record.processed === 1 ? '已处理' : '待处理',
					categoryStats: parsed.categoryStats,
					detectionItems: parsed.detectionItems,
					garbageTypeTags: parsed.garbageTypeTags,
				}
			},
			formatTime(isoStr) {
				if (!isoStr) return ''
				const d = new Date(isoStr)
				const pad = n => (n < 10 ? '0' + n : '' + n)
				return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
			},
			getImageUrl(path) {
				if (!path) return ''
				if (path.startsWith('http')) return path
				return config.baseUrl + path
			},
			previewImage(url) {
				if (url) {
					uni.previewImage({
						current: url,
						urls: [url],
					})
				}
			},
			chooseImage() {
				uni.chooseImage({
					count: 1,
					sourceType: ['camera', 'album'],
					sizeType: ['compressed'],
					success: (res) => {
						const tempFilePath = res.tempFilePaths[0]
						this.processImage = tempFilePath

						// #ifdef MP-WEIXIN
						const fs = uni.getFileSystemManager()
						fs.readFile({
							filePath: tempFilePath,
							encoding: 'base64',
							success: (fileRes) => {
								this.processImageBase64 = 'data:image/jpeg;base64,' + fileRes.data
							},
							fail: () => {
								uni.showToast({ title: '读取图片失败', icon: 'none' })
							}
						})
						// #endif

						// #ifndef MP-WEIXIN
						uni.getFileSystemManager && uni.getFileSystemManager().readFile({
							filePath: tempFilePath,
							encoding: 'base64',
							success: (fileRes) => {
								this.processImageBase64 = 'data:image/jpeg;base64,' + fileRes.data
							},
							fail: () => {
								this.processImageBase64 = ''
							}
						})
						// #endif
					}
				})
			},
			removeImage() {
				this.processImage = ''
				this.processImageBase64 = ''
			},
			onInputContent(e) {
				this.processContent = e.detail.value
			},
			selectTask(taskId) {
				const task = this.tasks.find(t => t.id === taskId)
				if (task && task.processed === 0) {
					this.selectedTaskId = taskId
					uni.showToast({ title: '已选择该任务', icon: 'none' })
				}
			},
			async submitProcess() {
				const { selectedTaskId, processImage, processContent, tasks } = this

				let taskId = selectedTaskId
				if (!taskId) {
					const firstPending = tasks.find(t => t.processed === 0)
					if (firstPending) {
						taskId = firstPending.id
						this.selectedTaskId = taskId
					} else {
						uni.showToast({ title: '没有待处理的任务', icon: 'none' })
						return
					}
				}

				if (!processImage && !processContent.trim()) {
					uni.showToast({ title: '请拍照或填写清扫说明', icon: 'none' })
					return
				}

				this.submitting = true
				try {
					const payload = {
						id: taskId,
						processed: 1,
						processContent: processContent.trim() || '清扫完成',
					}
					if (this.processImageBase64) {
						payload.processImageBase64 = this.processImageBase64
					}
					await put('/detection/record/process', payload)
					uni.showToast({ title: '提交成功', icon: 'success' })

					this.processContent = ''
					this.processImage = ''
					this.processImageBase64 = ''
					this.selectedTaskId = null

					setTimeout(() => {
						this.loadTasks()
					}, 800)
				} catch (err) {
					uni.showToast({ title: err.message || '提交失败', icon: 'none' })
				} finally {
					this.submitting = false
				}
			},
			async processAll() {
				const { tasks, processImage, processContent } = this
				const pendingTasks = tasks.filter(t => t.processed === 0)

				if (pendingTasks.length === 0) {
					uni.showToast({ title: '没有待处理的任务', icon: 'none' })
					return
				}

				if (!processImage && !processContent.trim()) {
					uni.showToast({ title: '请拍照或填写清扫说明', icon: 'none' })
					return
				}

				uni.showModal({
					title: '批量处理',
					content: `确定将 ${pendingTasks.length} 条待处理任务标记为已完成？`,
					success: async (res) => {
						if (res.confirm) {
							this.submitting = true
							try {
								const promises = pendingTasks.map(task => {
									const payload = {
										id: task.id,
										processed: 1,
										processContent: processContent.trim() || '清扫完成',
									}
									if (this.processImageBase64) {
										payload.processImageBase64 = this.processImageBase64
									}
									return put('/detection/record/process', payload)
								})

								await Promise.all(promises)
								uni.showToast({ title: '批量处理成功', icon: 'success' })

								this.processContent = ''
								this.processImage = ''
								this.processImageBase64 = ''
								this.selectedTaskId = null

								setTimeout(() => {
									this.loadTasks()
								}, 800)
							} catch (err) {
								uni.showToast({ title: err.message || '处理失败', icon: 'none' })
							} finally {
								this.submitting = false
							}
						}
					}
				})
			},
			onRefresh() {
				this.refreshing = true
				this.loadTasks()
				setTimeout(() => {
					this.refreshing = false
				}, 500)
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
		overflow: hidden;
	}

	.scroll-container {
		width: 100%;
		background-color: var(--color-bg);
	}

	.page-content {
		padding: 16rpx 24rpx;
		padding-bottom: calc(32rpx + env(safe-area-inset-bottom));
	}

	/* 状态 */
	.state-wrap {
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		padding: 200rpx 0;
		gap: 20rpx;
	}

	.state-wrap--empty {
		padding: 160rpx 0;
	}

	.state-text {
		font-size: 24rpx;
		color: var(--color-text-tertiary);
	}

	.state-text--main {
		font-size: 30rpx;
		color: var(--color-text-secondary);
	}

	.empty-icon {
		width: 80rpx;
		height: 100rpx;
	}

	/* 统计卡片 */
	.stats-card {
		padding: 32rpx;
		margin-bottom: 24rpx;
	}

	.stats-header {
		display: flex;
		justify-content: space-between;
		align-items: flex-start;
		margin-bottom: 28rpx;
		gap: 16rpx;
	}

	.stats-title {
		font-size: 32rpx;
		font-weight: 700;
		color: var(--color-text);
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
		flex: 1;
		min-width: 0;
	}

	.stats-location {
		font-size: 24rpx;
		color: var(--color-text-tertiary);
		flex-shrink: 0;
		background: var(--color-bg-input);
		padding: 4rpx 12rpx;
		border-radius: var(--radius-sm);
	}

	.stats-row {
		display: flex;
		align-items: center;
		justify-content: space-around;
		padding-top: 8rpx;
	}

	.stats-item {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 8rpx;
	}

	.stats-num {
		font-size: 40rpx;
		font-weight: 700;
		color: var(--color-text);
		font-variant-numeric: tabular-nums;
	}

	.stats-num--pending {
		color: var(--color-danger);
	}

	.stats-num--done {
		color: var(--color-primary);
	}

	.stats-label {
		font-size: 24rpx;
		color: var(--color-text-tertiary);
	}

	.stats-divider {
		width: 1rpx;
		height: 48rpx;
		background-color: var(--color-border-light);
	}

	/* 区块通用 */
	.section {
		margin-bottom: 24rpx;
	}

	.section-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		margin-bottom: 16rpx;
		padding: 0 8rpx;
	}

	.section-count {
		font-size: 24rpx;
		color: var(--color-text-tertiary);
	}

	/* 任务列表 */
	.task-list {
		padding: 0;
	}

	.task-item {
		background: var(--color-bg-card);
		border-radius: var(--radius-xl);
		padding: 24rpx;
		margin-bottom: 20rpx;
		box-shadow: 0 2rpx 12rpx var(--color-shadow);
		border: 1rpx solid rgba(0, 0, 0, 0.03);
		border-left: 4rpx solid transparent;
		transition: all 0.15s ease;
	}

	.task-item--pending {
		border-left-color: var(--color-danger);
	}

	.task-item--done {
		border-left-color: var(--color-primary);
		opacity: 0.85;
	}

	.task-item--selected {
		box-shadow: 0 4rpx 24rpx rgba(7, 193, 96, 0.15);
		border-left-width: 6rpx;
	}

	.task-item__header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		margin-bottom: 16rpx;
		gap: 16rpx;
	}

	.task-item__status {
		display: flex;
		align-items: center;
		gap: 8rpx;
		flex-shrink: 0;
	}

	.status-dot {
		width: 12rpx;
		height: 12rpx;
		border-radius: 50%;
		flex-shrink: 0;
	}

	.status-dot--pending {
		background-color: var(--color-danger);
		animation: pulse 1.5s ease-in-out infinite;
	}

	.status-dot--done {
		background-color: var(--color-primary);
	}

	.status-text {
		font-size: 24rpx;
		font-weight: 500;
		white-space: nowrap;
	}

	.status-text--pending {
		color: var(--color-danger);
	}

	.status-text--done {
		color: var(--color-primary);
	}

	.task-item__time {
		font-size: 22rpx;
		color: var(--color-text-placeholder);
		flex-shrink: 0;
		white-space: nowrap;
	}

	.task-item__body {
		display: flex;
		gap: 20rpx;
		align-items: flex-start;
	}

	.task-item__image {
		width: 160rpx;
		height: 120rpx;
		border-radius: var(--radius-md);
		flex-shrink: 0;
		background-color: var(--color-bg-input);
	}

	.task-item__info {
		flex: 1;
		min-width: 0;
		display: flex;
		flex-direction: column;
		gap: 10rpx;
	}

	.task-item__result {
		display: block;
		font-size: 28rpx;
		color: var(--color-text);
		font-weight: 500;
		line-height: 1.4;
		word-break: break-all;
	}

	.task-item__tags {
		display: flex;
		flex-wrap: wrap;
		gap: 8rpx;
	}

	.tag {
		font-size: 22rpx;
		padding: 4rpx 12rpx;
		border-radius: 8rpx;
		background-color: var(--color-danger-light);
		color: #c94043;
		line-height: 1.35;
	}

	.tag--recyclable {
		background-color: rgba(7, 193, 96, 0.08);
		color: #07a050;
	}

	.tag--hazardous {
		background-color: rgba(255, 107, 53, 0.08);
		color: #d9531e;
	}

	.tag--kitchen {
		background-color: rgba(255, 159, 0, 0.08);
		color: #cc8500;
	}

	.tag--other {
		background-color: rgba(108, 117, 125, 0.08);
		color: #6c757d;
	}

	/* 展开按钮 */
	.expand-section {
		display: flex;
		justify-content: center;
		padding: 8rpx 0 16rpx;
	}

	.expand-btn {
		display: flex;
		align-items: center;
		justify-content: center;
		gap: 8rpx;
		padding: 12rpx 32rpx;
		background: var(--color-primary-light);
		border-radius: var(--radius-full);
	}

	.expand-btn text {
		font-size: 26rpx;
		color: var(--color-primary);
		font-weight: 500;
		white-space: nowrap;
		line-height: 1.4;
	}

	.expand-arrow {
		width: 20rpx;
		height: 20rpx;
		flex-shrink: 0;
	}

	/* 操作区域 */
	.action-section {
		margin-top: 8rpx;
	}

	.action-card {
		padding: 28rpx;
	}

	.selected-hint {
		display: flex;
		flex-direction: column;
		align-items: center;
		padding: 16rpx;
		margin-bottom: 24rpx;
		background-color: var(--color-primary-light);
		border-radius: var(--radius-md);
		border: 1rpx solid rgba(7, 193, 96, 0.15);
	}

	.hint-main {
		font-size: 26rpx;
		color: var(--color-primary-dark);
		font-weight: 500;
	}

	.hint-sub {
		font-size: 22rpx;
		color: var(--color-text-tertiary);
		margin-top: 4rpx;
	}

	.form-group {
		margin-bottom: 24rpx;
	}

	.form-label {
		display: block;
		font-size: 28rpx;
		font-weight: 500;
		color: var(--color-text);
		margin-bottom: 12rpx;
	}

	.upload-box {
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		height: 200rpx;
		border: 2rpx dashed var(--color-border);
		border-radius: var(--radius-lg);
		background-color: var(--color-bg-input);
		gap: 12rpx;
		transition: all 0.2s ease;
	}

	.upload-box:active {
		background-color: var(--color-primary-light);
		border-color: var(--color-primary);
	}

	.upload-icon-wrap {
		width: 64rpx;
		height: 64rpx;
		border-radius: 50%;
		background: var(--color-primary-light);
		display: flex;
		align-items: center;
		justify-content: center;
	}

	.upload-icon {
		width: 32rpx;
		height: 32rpx;
		opacity: 0.6;
	}

	.upload-text {
		font-size: 26rpx;
		color: var(--color-text-placeholder);
	}

	.preview-box {
		position: relative;
		width: 100%;
		height: 280rpx;
		border-radius: var(--radius-lg);
		overflow: hidden;
		background-color: var(--color-bg-input);
	}

	.preview-img {
		width: 100%;
		height: 100%;
	}

	.preview-delete {
		position: absolute;
		top: 12rpx;
		right: 12rpx;
		width: 48rpx;
		height: 48rpx;
		border-radius: 50%;
		background-color: rgba(0, 0, 0, 0.5);
		display: flex;
		align-items: center;
		justify-content: center;
	}

	.preview-delete__text {
		color: #fff;
		font-size: 32rpx;
		line-height: 1;
	}

	.form-textarea {
		width: 100%;
		height: 160rpx;
		padding: 20rpx;
		border: 2rpx solid var(--color-border);
		border-radius: var(--radius-md);
		font-size: 28rpx;
		color: var(--color-text);
		box-sizing: border-box;
		background-color: var(--color-bg-input);
	}

	.btn-group {
		display: flex;
		flex-direction: column;
		gap: 16rpx;
		margin-top: 8rpx;
	}

	.btn-primary {
		width: 100%;
		height: 88rpx;
		background: linear-gradient(135deg, var(--color-primary) 0%, #06ad56 100%);
		color: #fff;
		font-size: 30rpx;
		font-weight: 600;
		border-radius: var(--radius-lg);
		border: none;
		box-shadow: 0 4rpx 16rpx rgba(7, 193, 96, 0.3);
		transition: all 0.2s ease;
		display: flex;
		align-items: center;
		justify-content: center;
		padding: 0;
		margin: 0;
	}

	.btn-primary::after {
		display: none;
	}

	.btn-primary:active {
		transform: scale(0.98);
		box-shadow: 0 2rpx 8rpx rgba(7, 193, 96, 0.2);
	}

	.btn-primary[disabled] {
		opacity: 0.6;
	}

	.btn-secondary {
		width: 100%;
		height: 88rpx;
		background: #fff;
		color: var(--color-primary);
		font-size: 30rpx;
		font-weight: 500;
		border-radius: var(--radius-lg);
		border: 2rpx solid var(--color-primary);
		transition: all 0.2s ease;
		display: flex;
		align-items: center;
		justify-content: center;
		padding: 0;
		margin: 0;
	}

	.btn-secondary::after {
		display: none;
	}

	.btn-secondary:active {
		background: var(--color-primary-light);
		transform: scale(0.98);
	}

	.btn-secondary[disabled] {
		opacity: 0.5;
	}

	/* 完成状态 */
	.done-section {
		display: flex;
		flex-direction: column;
		align-items: center;
		padding: 80rpx 0;
		gap: 16rpx;
	}

	.done-icon-wrap {
		width: 96rpx;
		height: 96rpx;
		border-radius: 50%;
		background: var(--color-primary-light);
		display: flex;
		align-items: center;
		justify-content: center;
		border: 2rpx solid rgba(7, 193, 96, 0.2);
	}

	.done-icon {
		font-size: 48rpx;
		color: var(--color-primary);
		font-weight: 700;
	}

	.done-text {
		font-size: 30rpx;
		color: var(--color-text-secondary);
	}

	@keyframes pulse {
		0%, 100% { opacity: 1; }
		50% { opacity: 0.4; }
	}
</style>
