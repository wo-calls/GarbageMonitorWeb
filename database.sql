-- =============================================================================
-- 智能垃圾分类监控系统 · MySQL 初始化脚本
-- 版本: MySQL 8.0+ | 字符集 utf8mb4
--
-- 使用: mysql -u root -p < database.sql
-- 说明: 新建库与全部表；末尾含可选演示数据（生产环境请删除示例 INSERT）
-- =============================================================================

CREATE DATABASE IF NOT EXISTS `garbage_classification_db`
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `garbage_classification_db`;

-- =============================================================================
-- 1. 表结构（按外键依赖顺序：user → camera → detection_record → notification）
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1.1 用户表
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `user` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL COMMENT '登录名',
  `password` varchar(255) NOT NULL COMMENT '密码哈希',
  `real_name` varchar(100) DEFAULT NULL COMMENT '真实姓名',
  `phone` varchar(20) DEFAULT NULL COMMENT '手机号',
  `email` varchar(100) DEFAULT NULL COMMENT '邮箱',
  `avatar` varchar(255) DEFAULT NULL COMMENT '头像路径或 URL',
  `role` int NOT NULL DEFAULT 0 COMMENT '角色: 0普通用户 1管理员',
  `status` int NOT NULL DEFAULT 1 COMMENT '状态: 0禁用 1启用',
  `created_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户';

-- -----------------------------------------------------------------------------
-- 1.2 监控摄像头表
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `camera` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL COMMENT '设备名称',
  `location` varchar(255) NOT NULL COMMENT '安装位置描述',
  `rtsp_url` varchar(500) DEFAULT NULL COMMENT 'RTSP 地址',
  `is_simulated` tinyint(1) NOT NULL DEFAULT 0 COMMENT '是否模拟: 0真实 1模拟',
  `simulated_video_path` varchar(500) DEFAULT NULL COMMENT '模拟视频相对路径',
  `longitude` decimal(10,7) DEFAULT NULL COMMENT '经度',
  `latitude` decimal(10,7) DEFAULT NULL COMMENT '纬度',
  `status` int NOT NULL DEFAULT 1 COMMENT '设备状态: 0离线 1在线',
  `user_id` bigint NOT NULL COMMENT '所属用户 ID',
  `created_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_camera_user_id` (`user_id`),
  CONSTRAINT `fk_camera_user_id` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='监控设备';

-- -----------------------------------------------------------------------------
-- 1.3 检测记录表
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `detection_record` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `camera_id` bigint NOT NULL COMMENT '摄像头 ID',
  `image_url` varchar(500) NOT NULL DEFAULT '' COMMENT '检测图片 URL',
  `detection_time` datetime NOT NULL COMMENT '检测时间',
  `detection_result` text NOT NULL COMMENT '检测结果 JSON',
  `processed` int NOT NULL DEFAULT 0 COMMENT '是否已处理: 0否 1是',
  `processed_content` text COMMENT '处理说明',
  `processed_image` varchar(500) DEFAULT NULL COMMENT '处理后图片 URL',
  `processed_time` datetime DEFAULT NULL COMMENT '处理时间',
  `created_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_detection_camera_id` (`camera_id`),
  KEY `idx_detection_time` (`detection_time`),
  KEY `idx_detection_processed` (`processed`),
  CONSTRAINT `fk_detection_camera_id` FOREIGN KEY (`camera_id`) REFERENCES `camera` (`id`)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='垃圾检测记录';

-- -----------------------------------------------------------------------------
-- 1.4 通知表（Web 推送 / 小程序任务关联）
--
-- detection_record_id : 关联 detection_record.id，用于跳转任务详情
-- record_id            : 清扫任务是否完成（0=未完成 1=已完成），与 detection_record.processed 同步
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `notification` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` bigint NOT NULL COMMENT '接收人用户 ID',
  `type` varchar(20) NOT NULL DEFAULT 'detection' COMMENT '类型: detection / offline',
  `summary` varchar(500) DEFAULT NULL COMMENT '检测类型',
  `camera_name` varchar(100) DEFAULT NULL COMMENT '摄像头名称快照',
  `camera_location` varchar(255) DEFAULT NULL COMMENT '位置快照',
  `detection_record_id` bigint DEFAULT NULL COMMENT '关联检测记录 ID',
  `record_id` tinyint NOT NULL DEFAULT 0 COMMENT '清扫任务完成: 0否 1是',
  `is_read` int NOT NULL DEFAULT 0 COMMENT '是否已读: 0否 1是',
  `sender_id` bigint DEFAULT NULL COMMENT '发送人用户 ID',
  `created_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_notification_user` (`user_id`),
  KEY `idx_notification_sender` (`sender_id`),
  KEY `idx_notification_detection_record` (`detection_record_id`),
  CONSTRAINT `fk_notification_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_notification_detection_record` FOREIGN KEY (`detection_record_id`) REFERENCES `detection_record` (`id`)
    ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='通知与清扫任务状态';

-- =============================================================================
-- 2. 可选演示数据（幂等插入；生产环境请删除本段）
-- =============================================================================
-- password 为占位字符串，不代表真实哈希，请通过注册/后台重置密码使用。
-- =============================================================================

INSERT INTO `user` (`username`, `password`, `real_name`, `phone`, `email`, `role`, `status`)
SELECT
  'admin',
  '123456',
  '系统管理员',
  '13800000000',
  'admin@example.com',
  1,
  1
WHERE NOT EXISTS (SELECT 1 FROM `user` WHERE `username` = 'admin');

INSERT INTO `user` (`username`, `password`, `real_name`, `phone`, `email`, `role`, `status`)
SELECT
  'user',
  '123456',
  '示例用户',
  '13900000000',
  'user@example.com',
  0,
  1
WHERE NOT EXISTS (SELECT 1 FROM `user` WHERE `username` = 'demo_user');

INSERT INTO `camera` (
  `name`, `location`, `rtsp_url`, `is_simulated`, `simulated_video_path`,
  `longitude`, `latitude`, `status`, `user_id`
)
SELECT
  '园区东门摄像头',
  '园区东门垃圾投放点',
  NULL,
  1,
  'videos/sample1.mp4',
  113.2643850,
  23.1291120,
  1,
  u.id
FROM `user` u
WHERE u.username = 'admin'
  AND NOT EXISTS (SELECT 1 FROM `camera` c WHERE c.name = '园区东门摄像头');

-- =============================================================================
-- 结束
-- =============================================================================
